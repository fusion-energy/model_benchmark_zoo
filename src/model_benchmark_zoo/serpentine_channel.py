import math

from .utils import BaseCommonGeometryObject


class SerpentineChannel(BaseCommonGeometryObject):
    """A block with a round coolant channel that winds back and forth through it.

    The channel is one long, thin solid of cylinders and half tori that meet
    tangentially, as in a cooled first wall or blanket plate. Each junction joins a
    face curved one way to a face curved two ways, and all of the channel's wall is
    shared with the block. The channel comes out through one face of the block at
    both ends, so its circular ends are shared by two faces of the block's outside.
    """

    def __init__(self, length=20, thickness=3, pitch=3, channel_radius=0.5,
                 straight=14, legs=4):
        if legs < 2 or legs % 2:
            raise ValueError("legs must be even, so that both ends come out of one face")
        if channel_radius >= pitch / 2:
            raise ValueError("channel_radius must be less than half the pitch")
        if channel_radius >= thickness / 2:
            raise ValueError("channel_radius must be less than half the thickness")
        if straight / 2 + pitch / 2 + channel_radius >= length / 2:
            raise ValueError("the bends must stay inside the block")
        self.length = length
        self.thickness = thickness
        self.pitch = pitch
        self.channel_radius = channel_radius
        self.straight = straight
        self.legs = legs

    def _leg_positions(self):
        """The y of each leg."""
        return [(i - (self.legs - 1) / 2) * self.pitch for i in range(self.legs)]

    def _bend_positions(self):
        """The centre of each bend, as x, y and the side it turns round on."""
        ys = self._leg_positions()
        return [((1 if i % 2 == 0 else -1) * self.straight / 2, (a + b) / 2,
                 1 if i % 2 == 0 else -1)
                for i, (a, b) in enumerate(zip(ys, ys[1:]))]

    def analytic_volumes(self):
        """Exact volume of the block round the channel and of the channel."""
        centreline = (
            self.legs * self.straight + (self.length - self.straight)
            + (self.legs - 1) * math.pi * self.pitch / 2
        )
        channel = math.pi * self.channel_radius ** 2 * centreline
        block = self.length * self.legs * self.pitch * self.thickness
        return (block - channel, channel)

    def _csg_model(self, materials):
        import openmc

        r = self.channel_radius
        half_width = self.legs * self.pitch / 2
        block = openmc.model.RectangularParallelepiped(
            -self.length / 2, self.length / 2, -half_width, half_width,
            -self.thickness / 2, self.thickness / 2, boundary_type="vacuum"
        )
        # The first and last legs run on to the face the channel comes out of.
        left = openmc.XPlane(x0=-self.straight / 2)
        right = openmc.XPlane(x0=self.straight / 2)
        parts = []
        for i, y in enumerate(self._leg_positions()):
            leg = -openmc.XCylinder(y0=y, z0=0, r=r) & -right
            parts.append(leg if i in (0, self.legs - 1) else leg & +left)
        for x, y, side in self._bend_positions():
            torus = openmc.ZTorus(x0=x, y0=y, a=self.pitch / 2, b=r, c=r)
            parts.append(-torus & (+right if side > 0 else -left))
        channel = openmc.Union(parts)

        cell1 = openmc.Cell(region=-block & ~channel, fill=materials[0])
        cell2 = openmc.Cell(region=-block & channel, fill=materials[1])
        geometry = openmc.Geometry([cell1, cell2])
        my_materials = openmc.Materials(materials)
        model = openmc.Model(geometry=geometry, materials=my_materials)
        return model

    def cadquery_assembly(self):
        import cadquery as cq

        ys = self._leg_positions()
        end = -self.length / 2
        path = cq.Workplane("XY").moveTo(end, ys[0])
        for (x, y, side), next_y in zip(self._bend_positions(), ys[1:]):
            path = path.lineTo(x, y - self.pitch / 2).threePointArc(
                (x + side * self.pitch / 2, y), (x, next_y))
        path = path.lineTo(end, ys[-1])
        channel = (
            cq.Workplane("YZ", origin=(end, ys[0], 0))
            .circle(self.channel_radius).sweep(path)
        )
        block = cq.Workplane("XY").box(
            self.length, self.legs * self.pitch, self.thickness).cut(channel)

        assembly = cq.Assembly(name="serpentine_channel")
        assembly.add(block)
        assembly.add(channel)
        return assembly
