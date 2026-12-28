import math

from .utils import BaseCommonGeometryObject


class FluidFilledPipe(BaseCommonGeometryObject):
    def __init__(self, height=40, outer_radius=1, inner_radius=0.9):

        if inner_radius >= outer_radius:
            raise ValueError("inner_radius should be less than outer_radius")

        self.height = height
        self.outer_radius = outer_radius
        self.inner_radius = inner_radius

    def analytic_volumes(self):
        """Exact volume of the pipe wall and of the fluid inside it."""
        return (
            math.pi * (self.outer_radius ** 2 - self.inner_radius ** 2)
            * self.height,
            math.pi * self.inner_radius ** 2 * self.height,
        )

    def _csg_model(self, materials):
        import openmc

        outer_cyl = openmc.ZCylinder(r=self.outer_radius, boundary_type="vacuum")
        inner_cyl = openmc.ZCylinder(r=self.inner_radius)
        z_top = openmc.ZPlane(z0=0.5 * self.height, boundary_type="vacuum")
        z_bot = openmc.ZPlane(z0=-0.5 * self.height, boundary_type="vacuum")

        region_pipe = -outer_cyl & +inner_cyl & +z_bot & -z_top
        region_fluid = -inner_cyl & +z_bot & -z_top

        cell1 = openmc.Cell(region=region_pipe, fill=materials[0])
        cell2 = openmc.Cell(region=region_fluid, fill=materials[1])

        geometry = openmc.Geometry([cell1, cell2])
        my_materials = openmc.Materials(materials)
        model = openmc.Model(geometry=geometry, materials=my_materials)
        return model

    def cadquery_assembly(self):
        import cadquery as cq

        fluid = cq.Workplane("XY").cylinder(self.height, self.inner_radius)
        pipe = cq.Workplane("XY").cylinder(self.height, self.outer_radius).cut(fluid)

        assembly = cq.Assembly(name="fluid_filled_pipe")
        assembly.add(pipe)
        assembly.add(fluid)
        return assembly
