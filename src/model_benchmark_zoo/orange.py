import math

from .utils import BaseCommonGeometryObject


class Orange(BaseCommonGeometryObject):
    """An orange: equal segments that meet along its axis, inside a peel.

    Every segment narrows to a point at both ends of the axis, so its curved face has
    only two sides. All the segments and the peel meet at those two points. The peel is a thin curved shell, its inside shared with every segment.
    """

    def __init__(self, number_of_segments=10, radius=4, peel_thickness=0.4):
        if number_of_segments < 3:
            raise ValueError("number_of_segments must be at least 3")
        if not 0 < peel_thickness < radius:
            raise ValueError("peel_thickness must be between 0 and radius")
        self.number_of_segments = number_of_segments
        self.radius = radius
        self.peel_thickness = peel_thickness

    def analytic_volumes(self):
        """Exact volume of each segment, then of the peel."""
        n = self.number_of_segments
        inside = 4 / 3 * math.pi * (self.radius - self.peel_thickness) ** 3
        whole = 4 / 3 * math.pi * self.radius ** 3
        return (inside / n,) * n + (whole - inside,)

    def _csg_model(self, materials):
        import openmc

        n = self.number_of_segments
        outside = openmc.Sphere(r=self.radius, boundary_type="vacuum")
        inside = openmc.Sphere(r=self.radius - self.peel_thickness)

        # Side i is the half of plane i that starts at the axis. Two planes bound a
        # segment, as its angle is less than half a turn.
        sides = []
        for i in range(n):
            angle = 2 * math.pi * i / n
            sides.append(openmc.Plane(a=-math.sin(angle), b=math.cos(angle), c=0, d=0))

        cells = [
            openmc.Cell(region=-inside & +sides[i] & -sides[(i + 1) % n],
                        fill=materials[0])
            for i in range(n)
        ]
        cells.append(openmc.Cell(region=-outside & +inside, fill=materials[1]))
        geometry = openmc.Geometry(cells)
        my_materials = openmc.Materials(materials)
        model = openmc.Model(geometry=geometry, materials=my_materials)
        return model

    def cadquery_assembly(self):
        import cadquery as cq

        n = self.number_of_segments
        inside_radius = self.radius - self.peel_thickness
        assembly = cq.Assembly(name="orange")
        for i in range(n):
            segment = cq.Workplane().sphere(inside_radius, angle3=360 / n)
            assembly.add(segment.rotate((0, 0, 0), (0, 0, 1), 360 * i / n))
        assembly.add(
            cq.Workplane().sphere(self.radius).cut(cq.Workplane().sphere(inside_radius))
        )
        return assembly
