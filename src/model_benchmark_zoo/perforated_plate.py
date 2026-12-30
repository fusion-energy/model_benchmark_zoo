import math

from .utils import BaseCommonGeometryObject


class PerforatedPlate(BaseCommonGeometryObject):
    """A flat plate with a square grid of round holes through it.

    Its two large faces are planar with a hundred inner loops each by default, so
    everything about their triangles comes from the holes: a flat face has no
    curvature to be sized by, and the ligaments between holes are narrower than the
    holes. A tube sheet or the grid of an ion source looks like this.
    """

    def __init__(self, holes=10, pitch=2, hole_radius=0.7, thickness=1):
        if holes < 1:
            raise ValueError("holes must be at least 1")
        if not 0 < hole_radius < pitch / 2:
            raise ValueError("hole_radius must be positive and less than half the pitch")
        if thickness <= 0:
            raise ValueError("thickness must be positive")
        self.holes = holes
        self.pitch = pitch
        self.hole_radius = hole_radius
        self.thickness = thickness

    def _centres(self):
        """The centre of each hole."""
        along = [(i - (self.holes - 1) / 2) * self.pitch for i in range(self.holes)]
        return [(x, y) for x in along for y in along]

    def analytic_volumes(self):
        """Exact volume, the plate less its holes."""
        cell = self.pitch ** 2 - math.pi * self.hole_radius ** 2
        return (self.holes ** 2 * cell * self.thickness,)

    def _csg_model(self, materials):
        import openmc

        half = self.holes * self.pitch / 2
        plate = openmc.model.RectangularParallelepiped(
            -half, half, -half, half, -self.thickness / 2, self.thickness / 2,
            boundary_type="vacuum"
        )
        region = -plate
        for x, y in self._centres():
            region &= +openmc.ZCylinder(x0=x, y0=y, r=self.hole_radius)

        cell1 = openmc.Cell(region=region, fill=materials[0])
        geometry = openmc.Geometry([cell1])
        my_materials = openmc.Materials(materials)
        model = openmc.Model(geometry=geometry, materials=my_materials)
        return model

    def cadquery_assembly(self):
        import cadquery as cq

        width = self.holes * self.pitch
        plate = (
            cq.Workplane("XY").box(width, width, self.thickness)
            .faces(">Z").workplane()
            .pushPoints(self._centres()).hole(2 * self.hole_radius)
        )
        assembly = cq.Assembly(name="perforated_plate")
        assembly.add(plate)
        return assembly
