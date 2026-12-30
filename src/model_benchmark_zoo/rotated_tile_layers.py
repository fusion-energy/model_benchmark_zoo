import math

from .utils import BaseCommonGeometryObject


class RotatedTileLayers(BaseCommonGeometryObject):
    """Two layers of square tiles, the upper one turned about the vertical axis.

    The tiles of one layer do not line up with those of the other, so the joints
    of the two layers cross. Each tile's contact face is cut by the outlines of
    several tiles in the other layer, into pieces with corners where the outlines
    cross and none of the solids has a vertex.
    """

    def __init__(self, tiles_per_side=3, tile_width=4, tile_thickness=2, angle=20):
        if tiles_per_side < 1:
            raise ValueError("tiles_per_side must be at least 1")
        for name, value in (("tile_width", tile_width),
                            ("tile_thickness", tile_thickness)):
            if value <= 0:
                raise ValueError(f"{name} must be positive")
        self.tiles_per_side = tiles_per_side
        self.tile_width = tile_width
        self.tile_thickness = tile_thickness
        self.angle = angle

    def analytic_volumes(self):
        """Exact volume of each tile, the lower layer first."""
        tile = self.tile_width ** 2 * self.tile_thickness
        return (tile,) * (2 * self.tiles_per_side ** 2)

    def _joints(self):
        """Positions of the layer's outer sides and of the joints between them."""
        n = self.tiles_per_side
        return [(i - n / 2) * self.tile_width for i in range(n + 1)]

    def _csg_model(self, materials):
        import openmc

        n = self.tiles_per_side
        bottom = openmc.ZPlane(z0=-self.tile_thickness, boundary_type="vacuum")
        middle = openmc.ZPlane(z0=0)
        top = openmc.ZPlane(z0=self.tile_thickness, boundary_type="vacuum")

        cells = []
        for angle, material, slab in (
            (0, materials[0], +bottom & -middle),
            (self.angle, materials[1], +middle & -top),
        ):
            c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
            # the layer's own x and y directions
            across = [openmc.Plane(a=c, b=s, c=0, d=d) for d in self._joints()]
            along = [openmc.Plane(a=-s, b=c, c=0, d=d) for d in self._joints()]
            for i in range(n):
                for j in range(n):
                    cells.append(openmc.Cell(
                        region=slab & +across[i] & -across[i + 1]
                        & +along[j] & -along[j + 1],
                        fill=material,
                    ))
        geometry = openmc.Geometry(cells)
        my_materials = openmc.Materials(materials)
        model = openmc.Model(geometry=geometry, materials=my_materials)
        return model

    def cadquery_assembly(self):
        import cadquery as cq

        n, w, t = self.tiles_per_side, self.tile_width, self.tile_thickness
        joints = self._joints()
        assembly = cq.Assembly(name="rotated_tile_layers")
        for angle, z in ((0, -t), (self.angle, 0)):
            for i in range(n):
                for j in range(n):
                    assembly.add(
                        cq.Workplane("XY").box(w, w, t, centered=False)
                        .translate((joints[i], joints[j], z))
                        .rotate((0, 0, 0), (0, 0, 1), angle)
                    )
        return assembly
