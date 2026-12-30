import math

from .utils import BaseCommonGeometryObject


class DistantSphereInBox(BaseCommonGeometryObject):
    """A sphere filling a cavity in a box, a long way from the origin.

    The same shapes as :class:`SphereInBox`, so any difference between the two is
    down to where they are. Coordinates a thousand times the size of the model leave
    fewer digits for its details, which shows up in tolerances that are fixed
    distances and in anything stored in single precision. CAD drawn in the
    coordinates of a whole plant is like this.
    """

    def __init__(self, box_width=10, sphere_radius=4, distance=10000):
        if not 0 < sphere_radius < box_width / 2:
            raise ValueError("the sphere must fit inside the box")
        self.box_width = box_width
        self.sphere_radius = sphere_radius
        self.distance = distance

    def analytic_volumes(self):
        """Exact volume of the box round the sphere and of the sphere."""
        sphere = 4 / 3 * math.pi * self.sphere_radius ** 3
        return (self.box_width ** 3 - sphere, sphere)

    def _csg_model(self, materials):
        import openmc

        d = self.distance
        low, high = d - self.box_width / 2, d + self.box_width / 2
        box = openmc.model.RectangularParallelepiped(
            low, high, low, high, low, high, boundary_type="vacuum"
        )
        sphere = openmc.Sphere(x0=d, y0=d, z0=d, r=self.sphere_radius)

        cell1 = openmc.Cell(region=-box & +sphere, fill=materials[0])
        cell2 = openmc.Cell(region=-sphere, fill=materials[1])
        geometry = openmc.Geometry([cell1, cell2])
        my_materials = openmc.Materials(materials)
        model = openmc.Model(geometry=geometry, materials=my_materials)
        return model

    def cadquery_assembly(self):
        import cadquery as cq

        centre = (self.distance,) * 3
        sphere = cq.Workplane("XY").sphere(self.sphere_radius).translate(centre)
        box = cq.Workplane("XY").box(
            self.box_width, self.box_width, self.box_width).translate(centre).cut(sphere)

        assembly = cq.Assembly(name="distant_sphere_in_box")
        assembly.add(box)
        assembly.add(sphere)
        return assembly
