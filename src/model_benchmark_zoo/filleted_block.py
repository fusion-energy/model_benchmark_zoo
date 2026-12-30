import math

from .utils import BaseCommonGeometryObject


class FilletedBlock(BaseCommonGeometryObject):
    """A cube with a very small fillet along one edge.

    The fillet is a sliver of a face, two hundred times longer than its radius by
    default, between two faces as large as the cube. Its curvature asks for tiny
    triangles while its neighbours need none, so a mesher has to grade steeply or
    pay for the fillet's size everywhere. CAD made for manufacture is full of these.
    """

    def __init__(self, width=10, fillet_radius=0.05):
        if not 0 < fillet_radius < width:
            raise ValueError("fillet_radius must be positive and less than the width")
        self.width = width
        self.fillet_radius = fillet_radius

    def analytic_volumes(self):
        """Exact volume, the cube less what the fillet takes off its edge."""
        off = (1 - math.pi / 4) * self.fillet_radius ** 2
        return (self.width ** 3 - off * self.width,)

    def _csg_model(self, materials):
        import openmc

        w = self.width / 2
        r = self.fillet_radius
        cube = openmc.model.RectangularParallelepiped(
            -w, w, -w, w, -w, w, boundary_type="vacuum"
        )
        # Along y, at the edge where x and z are largest.
        fillet = openmc.YCylinder(x0=w - r, z0=w - r, r=r, boundary_type="vacuum")
        below = openmc.ZPlane(z0=w - r)
        beside = openmc.XPlane(x0=w - r)
        region = -cube & (-fillet | -below | -beside)

        cell1 = openmc.Cell(region=region, fill=materials[0])
        geometry = openmc.Geometry([cell1])
        my_materials = openmc.Materials(materials)
        model = openmc.Model(geometry=geometry, materials=my_materials)
        return model

    def cadquery_assembly(self):
        import cadquery as cq

        block = (
            cq.Workplane("XY").box(self.width, self.width, self.width)
            .edges(">X and >Z").fillet(self.fillet_radius)
        )
        assembly = cq.Assembly(name="filleted_block")
        assembly.add(block)
        return assembly
