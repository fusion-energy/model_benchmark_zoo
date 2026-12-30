import math

from .utils import BaseCommonGeometryObject


class ConeTouchingPlate(BaseCommonGeometryObject):
    """A cone standing on its tip in the middle of a flat plate.

    The two solids share a single point, as :class:`TangentSpheres` do, but here it
    is the cone's apex, where its surface has no normal, against the inside of a
    planar face that has no vertex there. Merging the two at that point leaves a
    vertex in the middle of the plate's face for a mesher to respect, and the
    gap between them closes to nothing at a fixed angle all round it.
    """

    def __init__(self, plate_width=12, plate_thickness=4, cone_radius=4,
                 cone_height=6):
        for name, value in (("plate_width", plate_width),
                            ("plate_thickness", plate_thickness),
                            ("cone_radius", cone_radius),
                            ("cone_height", cone_height)):
            if value <= 0:
                raise ValueError(f"{name} must be positive")
        self.plate_width = plate_width
        self.plate_thickness = plate_thickness
        self.cone_radius = cone_radius
        self.cone_height = cone_height

    def analytic_volumes(self):
        """Exact volume of the plate and of the cone."""
        return (
            self.plate_width ** 2 * self.plate_thickness,
            math.pi * self.cone_radius ** 2 * self.cone_height / 3,
        )

    def _csg_model(self, materials):
        import openmc

        w = self.plate_width / 2
        plate = openmc.model.RectangularParallelepiped(
            -w, w, -w, w, -self.plate_thickness, 0, boundary_type="vacuum"
        )
        cone = openmc.ZCone(r2=(self.cone_radius / self.cone_height) ** 2,
                            boundary_type="vacuum")
        tip = openmc.ZPlane(z0=0, boundary_type="vacuum")
        top = openmc.ZPlane(z0=self.cone_height, boundary_type="vacuum")

        cell1 = openmc.Cell(region=-plate, fill=materials[0])
        cell2 = openmc.Cell(region=-cone & +tip & -top, fill=materials[1])
        geometry = openmc.Geometry([cell1, cell2])
        my_materials = openmc.Materials(materials)
        model = openmc.Model(geometry=geometry, materials=my_materials)
        return model

    def cadquery_assembly(self):
        import cadquery as cq

        assembly = cq.Assembly(name="cone_touching_plate")
        assembly.add(
            cq.Workplane("XY").box(
                self.plate_width, self.plate_width, self.plate_thickness,
                centered=(True, True, False),
            ).translate((0, 0, -self.plate_thickness))
        )
        assembly.add(cq.Workplane().add(
            cq.Solid.makeCone(0, self.cone_radius, self.cone_height)))
        return assembly
