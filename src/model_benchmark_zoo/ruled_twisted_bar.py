import math

from .utils import BaseCommonGeometryObject


class RuledTwistedBar(BaseCommonGeometryObject):
    """A bar between a square and the same square turned about the bar's axis.

    Straight lines join each corner to its turned copy, so each side is a
    hyperbolic paraboloid: a doubly curved, saddle shaped face with no straight
    direction along its mean curvature, bounded by four straight edges. CSG has it
    exactly as a general quadric, which a bar twisted along helices is not.

    A mesher that sizes a face by its edges alone sees four straight ones and
    leaves the face as two flat triangles, which is what makes it worth meshing.
    """

    def __init__(self, width=10, height=30, angle=40):
        if width <= 0 or height <= 0:
            raise ValueError("width and height must be positive")
        # From 45 degrees on, the nearest corner is no longer the turned copy.
        if not 0 < angle < 45:
            raise ValueError("angle must be between 0 and 45 degrees")
        self.width = width
        self.height = height
        self.angle = angle

    def _corners(self):
        """The corners of the square at the bottom and of the one at the top."""
        w = self.width / 2
        cos = math.cos(math.radians(self.angle))
        sin = math.sin(math.radians(self.angle))
        bottom = [(-w, -w), (w, -w), (w, w), (-w, w)]
        top = [(cos * x - sin * y, sin * x + cos * y) for x, y in bottom]
        return bottom, top

    def analytic_volumes(self):
        """Exact volume, the integral of the square cross-section.

        A fraction t of the way up, the square's side squared has shrunk by a
        factor of 1 - 2 t (1 - t) (1 - cos(angle)).
        """
        shrink = (1 - math.cos(math.radians(self.angle))) / 3
        return (self.width ** 2 * self.height * (1 - shrink),)

    def _csg_model(self, materials):
        import openmc

        h = self.height
        region = (+openmc.ZPlane(z0=0, boundary_type="vacuum")
                  & -openmc.ZPlane(z0=h, boundary_type="vacuum"))
        bottom, top = self._corners()
        for i in range(4):
            # At height z this side is the line through p + P z along d + D z.
            (px, py), (qx, qy) = bottom[i], bottom[(i + 1) % 4]
            (tx, ty), (ux, uy) = top[i], top[(i + 1) % 4]
            dx, dy = qx - px, qy - py
            Px, Py = (tx - px) / h, (ty - py) / h
            Dx, Dy = (ux - tx - dx) / h, (uy - ty - dy) / h
            # Negative to the left of that line, which is inside the bar.
            side = openmc.Quadric(
                c=Py * Dx - Px * Dy, e=-Dx, f=Dy, g=dy, h=-dx,
                j=py * Dx + Py * dx - px * Dy - Px * dy,
                k=py * dx - px * dy,
                boundary_type="vacuum",
            )
            region &= -side

        cell1 = openmc.Cell(region=region, fill=materials[0])
        geometry = openmc.Geometry([cell1])
        my_materials = openmc.Materials(materials)
        model = openmc.Model(geometry=geometry, materials=my_materials)
        return model

    def cadquery_assembly(self):
        import cadquery as cq

        bottom, top = self._corners()
        bar = (
            cq.Workplane("XY").polyline(bottom).close()
            .workplane(offset=self.height).polyline(top).close()
            .loft(ruled=True)
        )
        assembly = cq.Assembly(name="ruled_twisted_bar")
        assembly.add(bar)
        return assembly
