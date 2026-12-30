import math

from .utils import BaseCommonGeometryObject


class NearlyTouchingSpheres(BaseCommonGeometryObject):
    """Two spheres a hundred thousandth of their size apart, pole to pole.

    The spheres do not touch, unlike :class:`TangentSpheres`. CadQuery gives a
    sphere a vertex at each pole, and here one sphere's vertex is ``gap`` from the
    other's, close enough for a loose tolerance to join two solids that are
    separate.
    """

    def __init__(self, radius1=5, radius2=4, gap=1e-4):
        for name, value in (("radius1", radius1), ("radius2", radius2), ("gap", gap)):
            if value <= 0:
                raise ValueError(f"{name} must be positive")
        self.radius1 = radius1
        self.radius2 = radius2
        self.gap = gap

    def analytic_volumes(self):
        """Exact volume of each sphere."""
        return tuple(4 / 3 * math.pi * r ** 3 for r in (self.radius1, self.radius2))

    def _centres(self):
        """Heights of the two centres. The gap starts at z = 0 and goes up."""
        return -self.radius1, self.gap + self.radius2

    def _csg_model(self, materials):
        import openmc

        z1, z2 = self._centres()
        sphere1 = openmc.Sphere(z0=z1, r=self.radius1, boundary_type="vacuum")
        sphere2 = openmc.Sphere(z0=z2, r=self.radius2, boundary_type="vacuum")

        cell1 = openmc.Cell(region=-sphere1, fill=materials[0])
        cell2 = openmc.Cell(region=-sphere2, fill=materials[1])
        geometry = openmc.Geometry([cell1, cell2])
        my_materials = openmc.Materials(materials)
        model = openmc.Model(geometry=geometry, materials=my_materials)
        return model

    def cadquery_assembly(self):
        import cadquery as cq

        z1, z2 = self._centres()
        assembly = cq.Assembly(name="nearly_touching_spheres")
        assembly.add(cq.Workplane().sphere(self.radius1).translate((0, 0, z1)))
        assembly.add(cq.Workplane().sphere(self.radius2).translate((0, 0, z2)))
        return assembly
