import math

from .utils import BaseCommonGeometryObject


class ArmouredTorus(BaseCommonGeometryObject):
    """A hollow toroidal wall with a thin layer of armour on its inside.

    The first wall of a tokamak: the armour is a hundred times thinner than the
    minor radius it follows. Facets coarse enough for a surface of that radius sag
    by more than the armour is thick, so its two faces cross unless a mesher sizes
    them by the layer between them. Unlike :class:`Nestedtorus`, which is solid to
    its core, there is void inside, as there is where the plasma goes.
    """

    def __init__(self, major_radius=30, minor_radius=10, armour_thickness=0.1,
                 wall_thickness=1):
        if armour_thickness <= 0 or wall_thickness <= 0 or minor_radius <= 0:
            raise ValueError("the minor radius and both thicknesses must be positive")
        if minor_radius + armour_thickness + wall_thickness >= major_radius:
            raise ValueError("the torus must not reach its axis")
        self.major_radius = major_radius
        self.minor_radius = minor_radius
        self.armour_thickness = armour_thickness
        self.wall_thickness = wall_thickness

    def _radii(self):
        """The minor radii of the three surfaces, from the inside."""
        interface = self.minor_radius + self.armour_thickness
        return self.minor_radius, interface, interface + self.wall_thickness

    def analytic_volumes(self):
        """Exact volume of the armour and of the wall."""
        inner, interface, outer = self._radii()
        ring = 2 * math.pi ** 2 * self.major_radius
        return (ring * (interface ** 2 - inner ** 2),
                ring * (outer ** 2 - interface ** 2))

    def _csg_model(self, materials):
        import openmc

        inner, interface, outer = (
            openmc.ZTorus(a=self.major_radius, b=r, c=r) for r in self._radii())
        outer.boundary_type = "vacuum"

        cell1 = openmc.Cell(region=+inner & -interface, fill=materials[0])
        cell2 = openmc.Cell(region=+interface & -outer, fill=materials[1])
        geometry = openmc.Geometry([cell1, cell2])
        my_materials = openmc.Materials(materials)
        model = openmc.Model(geometry=geometry, materials=my_materials)
        return model

    def cadquery_assembly(self):
        import cadquery as cq

        inner, interface, outer = (
            cq.Workplane().add(cq.Solid.makeTorus(self.major_radius, r))
            for r in self._radii())
        assembly = cq.Assembly(name="armoured_torus")
        assembly.add(interface.cut(inner))
        assembly.add(outer.cut(interface))
        return assembly
