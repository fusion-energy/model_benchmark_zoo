import math

from .utils import BaseCommonGeometryObject


class MeetingWedges(BaseCommonGeometryObject):
    """A cylinder cut into equal wedges that all meet along its axis.

    Every wedge has the axis as an edge, so one edge belongs to all of the solids
    at once, where a T-shaped junction has three to an edge. The wedges have to
    divide that edge the same way, and each flat side is shared with the next
    wedge round. The materials alternate, so the number of wedges is even.
    """

    def __init__(self, number_of_wedges=12, radius=5, height=10):
        if number_of_wedges < 4 or number_of_wedges % 2:
            raise ValueError("number_of_wedges must be even and at least 4")
        for name, value in (("radius", radius), ("height", height)):
            if value <= 0:
                raise ValueError(f"{name} must be positive")
        self.number_of_wedges = number_of_wedges
        self.radius = radius
        self.height = height

    def analytic_volumes(self):
        """Exact volume of each wedge."""
        n = self.number_of_wedges
        return (math.pi * self.radius ** 2 * self.height / n,) * n

    def _direction(self, i):
        """Unit vector along the side between wedge i - 1 and wedge i."""
        angle = 2 * math.pi * i / self.number_of_wedges
        return math.cos(angle), math.sin(angle)

    def _csg_model(self, materials):
        import openmc

        n = self.number_of_wedges
        cylinder = openmc.ZCylinder(r=self.radius, boundary_type="vacuum")
        bottom = openmc.ZPlane(z0=0, boundary_type="vacuum")
        top = openmc.ZPlane(z0=self.height, boundary_type="vacuum")

        # A plane through the axis is the side of two wedges, opposite each other.
        planes = []
        for i in range(n // 2):
            x, y = self._direction(i)
            planes.append(openmc.Plane(a=-y, b=x, c=0, d=0))

        def left_of(i):
            """The half space anticlockwise of side i."""
            i %= n
            return +planes[i] if i < n // 2 else -planes[i - n // 2]

        def right_of(i):
            i %= n
            return -planes[i] if i < n // 2 else +planes[i - n // 2]

        cells = [
            openmc.Cell(
                region=left_of(i) & right_of(i + 1) & -cylinder & +bottom & -top,
                fill=materials[i % 2],
            )
            for i in range(n)
        ]
        geometry = openmc.Geometry(cells)
        my_materials = openmc.Materials(materials)
        model = openmc.Model(geometry=geometry, materials=my_materials)
        return model

    def cadquery_assembly(self):
        import cadquery as cq

        r = self.radius
        assembly = cq.Assembly(name="meeting_wedges")
        for i in range(self.number_of_wedges):
            start, middle, end = (
                tuple(r * c for c in self._direction(i + step)) for step in (0, 0.5, 1)
            )
            assembly.add(
                cq.Workplane("XY").lineTo(*start).threePointArc(middle, end).close()
                .extrude(self.height)
            )
        return assembly
