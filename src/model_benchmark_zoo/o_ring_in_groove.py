import math

from .utils import BaseCommonGeometryObject


class ORingInGroove(BaseCommonGeometryObject):
    """An O-ring in the groove of a flange, closed by a flat lid.

    The ring touches the floor of the groove and the lid along a whole circle each,
    where :class:`TangentSpheres` touch at a point and :class:`CylinderTangentToPlate`
    along a straight line. With no ``clearance`` it touches both walls of the groove
    too. The space left between the ring and the groove closes to nothing at every one
    of those circles.
    """

    def __init__(self, ring_radius=6, section_radius=1, clearance=0,
                 flange_radius=9, flange_thickness=4, lid_thickness=2):
        for name, value in (("ring_radius", ring_radius),
                            ("section_radius", section_radius),
                            ("flange_radius", flange_radius),
                            ("flange_thickness", flange_thickness),
                            ("lid_thickness", lid_thickness)):
            if value <= 0:
                raise ValueError(f"{name} must be positive")
        if clearance < 0:
            raise ValueError("clearance must not be negative")
        if section_radius + clearance >= ring_radius:
            raise ValueError("the groove must not reach the axis")
        if ring_radius + section_radius + clearance >= flange_radius:
            raise ValueError("the groove must be inside the flange")
        if 2 * section_radius >= flange_thickness:
            raise ValueError("the groove must not go through the flange")
        self.ring_radius = ring_radius
        self.section_radius = section_radius
        self.clearance = clearance
        self.flange_radius = flange_radius
        self.flange_thickness = flange_thickness
        self.lid_thickness = lid_thickness

    def _groove_radii(self):
        """Radii of the groove's inner and outer walls."""
        half_width = self.section_radius + self.clearance
        return self.ring_radius - half_width, self.ring_radius + half_width

    def analytic_volumes(self):
        """Exact volume of the flange, of the ring and of the lid."""
        inner, outer = self._groove_radii()
        area = math.pi * self.flange_radius ** 2
        groove = math.pi * (outer ** 2 - inner ** 2) * 2 * self.section_radius
        return (
            area * self.flange_thickness - groove,
            2 * math.pi ** 2 * self.ring_radius * self.section_radius ** 2,
            area * self.lid_thickness,
        )

    def _csg_model(self, materials):
        import openmc

        r = self.section_radius
        inner, outer = self._groove_radii()
        side = openmc.ZCylinder(r=self.flange_radius, boundary_type="vacuum")
        bottom = openmc.ZPlane(z0=r - self.flange_thickness, boundary_type="vacuum")
        floor = openmc.ZPlane(z0=-r)
        joint = openmc.ZPlane(z0=r)
        top = openmc.ZPlane(z0=r + self.lid_thickness, boundary_type="vacuum")
        inner_wall = openmc.ZCylinder(r=inner)
        outer_wall = openmc.ZCylinder(r=outer)
        ring = openmc.ZTorus(a=self.ring_radius, b=r, c=r)

        groove = +floor & +inner_wall & -outer_wall
        cell1 = openmc.Cell(region=-side & +bottom & -joint & ~groove,
                            fill=materials[0])
        cell2 = openmc.Cell(region=-ring, fill=materials[1])
        cell3 = openmc.Cell(region=-side & +joint & -top, fill=materials[0])
        geometry = openmc.Geometry([cell1, cell2, cell3])
        my_materials = openmc.Materials(materials)
        model = openmc.Model(geometry=geometry, materials=my_materials)
        return model

    def cadquery_assembly(self):
        import cadquery as cq

        r = self.section_radius
        inner, outer = self._groove_radii()
        assembly = cq.Assembly(name="o_ring_in_groove")
        assembly.add(
            cq.Workplane("XY", origin=(0, 0, r - self.flange_thickness))
            .circle(self.flange_radius).extrude(self.flange_thickness)
            .cut(cq.Workplane("XY", origin=(0, 0, -r))
                 .circle(outer).circle(inner).extrude(2 * r))
        )
        assembly.add(cq.Workplane().add(cq.Solid.makeTorus(self.ring_radius, r)))
        assembly.add(
            cq.Workplane("XY", origin=(0, 0, r))
            .circle(self.flange_radius).extrude(self.lid_thickness)
        )
        return assembly
