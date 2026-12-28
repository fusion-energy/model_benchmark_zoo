import math

from .utils import BaseCommonGeometryObject


class SphereWithUnequalHoles(BaseCommonGeometryObject):
    def __init__(self, sphere_radius=5, large_hole_radius=1, small_hole_radius=0.8):

        if small_hole_radius >= large_hole_radius:
            raise ValueError(
                "small_hole_radius should be less than large_hole_radius"
            )
        if math.hypot(large_hole_radius, small_hole_radius) >= sphere_radius:
            raise ValueError("the holes should cross inside the sphere")

        self.sphere_radius = sphere_radius
        self.large_hole_radius = large_hole_radius
        self.small_hole_radius = small_hole_radius

    def analytic_volumes(self):
        """Exact volume of the sphere less the two holes.

        The sphere less one hole is a napkin ring, and each hole removes the
        rest of the sphere. Where the holes cross is removed twice, so it is
        added back: 8 b^2 times the integral over a quarter turn of
        cos(t)^2 sqrt(a^2 - b^2 sin(t)^2), for hole radii a > b. The integrand
        is smooth and periodic, so the trapezium rule gives that to round-off.
        """
        r, a, b = self.sphere_radius, self.large_hole_radius, self.small_hole_radius
        ball = 4 / 3 * math.pi * r ** 3
        rings = sum(4 / 3 * math.pi * (r ** 2 - h ** 2) ** 1.5 for h in (a, b))
        n = 1000
        crossing = 8 * b ** 2 * (math.pi / 2 / n) * (a / 2 + sum(
            math.cos(t) ** 2 * math.sqrt(a ** 2 - (b * math.sin(t)) ** 2)
            for t in (math.pi / 2 * i / n for i in range(1, n))
        ))
        return (rings - ball + crossing,)

    def _csg_model(self, materials):
        import openmc

        sphere = openmc.Sphere(r=self.sphere_radius, boundary_type="vacuum")
        large_hole = openmc.ZCylinder(r=self.large_hole_radius)
        small_hole = openmc.XCylinder(r=self.small_hole_radius)

        region_material = -sphere & +large_hole & +small_hole

        cell1 = openmc.Cell(region=region_material, fill=materials[0])

        geometry = openmc.Geometry([cell1])
        my_materials = openmc.Materials(materials)
        model = openmc.Model(geometry=geometry, materials=my_materials)
        return model

    def cadquery_assembly(self):
        import cadquery as cq

        length = 3 * self.sphere_radius
        large_hole = cq.Workplane("XY").cylinder(length, self.large_hole_radius)
        small_hole = cq.Workplane("YZ").cylinder(length, self.small_hole_radius)
        sphere = cq.Workplane().sphere(self.sphere_radius)

        assembly = cq.Assembly(name="sphere_with_unequal_holes")
        assembly.add(sphere.cut(large_hole).cut(small_hole))
        return assembly
