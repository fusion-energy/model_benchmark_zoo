"""Models whose CAD faces are B-splines rather than analytic surfaces.

Real inputs, such as the STEP files GEOUNED writes, are NURBS heavy, but no face of
any model in the zoo was a B-spline: every curved one is a sphere, cylinder, cone,
torus, surface of revolution or surface of extrusion. Even TruncatedCone, which is
built by lofting between two different circles, comes back with an analytic conical
face because OCCT recognises what the loft produced.

The models here are converted to B-splines after being built, with
``BRepBuilderAPI_NurbsConvert``. That keeps the geometry exact, since a rational
B-spline represents a conic section exactly, so each one still has a CSG equivalent
that is right to the last digit rather than to a fitting tolerance. A shape whose
surface is genuinely arbitrary, a loft between a circle and a square say, has no CSG
equivalent at all and so cannot be compared the way this collection compares things.
"""

import math

from .utils import BaseCommonGeometryObject


def _to_nurbs(shape):
    """Return `shape` with every face converted to a B-spline surface.

    The conversion is exact rather than a fit. A rational B-spline can represent a
    circle, and so a cylinder or a cone, with no error at all, which is what lets
    these models keep an analytic CSG counterpart.
    """
    import cadquery as cq
    from OCP.BRepBuilderAPI import BRepBuilderAPI_NurbsConvert

    return cq.Shape.cast(BRepBuilderAPI_NurbsConvert(shape.wrapped, True).Shape())


class NurbsCylinder(BaseCommonGeometryObject):
    """A cylinder whose curved face is a rational B-spline.

    The control case. It is the same shape as :class:`Cylinder`, so anything that
    differs between the two is down to the representation of the face and not to the
    geometry, which makes it the model to reach for when deciding whether a NURBS
    input is being handled worse than an analytic one.
    """

    def __init__(self, radius=5, height=10):
        if radius <= 0 or height <= 0:
            raise ValueError("radius and height must both be positive")
        self.radius = radius
        self.height = height

    def analytic_volumes(self):
        """Exact volume, pi r squared times the height.

        The conversion to B-splines is exact, so this is the volume of the
        analytic cylinder the faces came from."""
        return (
            math.pi * self.radius ** 2 * self.height,
        )

    def _csg_model(self, materials):
        import openmc

        cylinder = openmc.ZCylinder(r=self.radius, boundary_type="vacuum")
        z_top = openmc.ZPlane(z0=self.height / 2, boundary_type="vacuum")
        z_bot = openmc.ZPlane(z0=-self.height / 2, boundary_type="vacuum")

        region = -cylinder & +z_bot & -z_top

        cell = openmc.Cell(region=region, fill=materials[0])

        geometry = openmc.Geometry([cell])
        my_materials = openmc.Materials(materials)
        model = openmc.Model(geometry=geometry, materials=my_materials)
        return model

    def cadquery_assembly(self):
        import cadquery as cq

        assembly = cq.Assembly(name="nurbs_cylinder")
        cylinder = cq.Workplane("XY").cylinder(self.height, self.radius)
        assembly.add(_to_nurbs(cylinder.val()))
        return assembly


class NurbsTruncatedCone(BaseCommonGeometryObject):
    """A frustum lofted between two circles, with its faces left as B-splines.

    The lofted shape between two different cross-sections that #52 asked for. The
    loft itself is not the new part, since :class:`TruncatedCone` is built the same
    way; what is new is that the surface it produced is kept as a B-spline instead
    of being handed back as the cone OCCT recognises it to be.

    The two radii differ, so the B-spline is not the degenerate case of a constant
    cross-section and its control points move in both parameters.
    """

    def __init__(self, height=10, bottom_radius=5, top_radius=2):
        if bottom_radius <= top_radius:
            raise ValueError("bottom_radius should be greater than top_radius")
        if top_radius <= 0:
            raise ValueError("top_radius should be greater than 0")
        self.height = height
        self.bottom_radius = bottom_radius
        self.top_radius = top_radius

    def analytic_volumes(self):
        """Exact volume of the frustum.

        The conversion to B-splines is exact, so this is the volume of the
        analytic frustum the loft produced."""
        return (
            math.pi * self.height / 3
            * (self.bottom_radius ** 2
            + self.bottom_radius * self.top_radius
            + self.top_radius ** 2),
        )

    def _csg_model(self, materials):
        import openmc

        h = self.height
        r_bot = self.bottom_radius
        r_top = self.top_radius

        # Apex is above the frustum, where the two radii would converge to zero
        z_apex = 0.5 * h * (r_top + r_bot) / (r_bot - r_top)
        r2 = ((r_bot - r_top) / h) ** 2

        cone = openmc.ZCone(z0=z_apex, r2=r2)
        z_top = openmc.ZPlane(z0=0.5 * h, boundary_type="vacuum")
        z_bot = openmc.ZPlane(z0=-0.5 * h, boundary_type="vacuum")

        region = -cone & +z_bot & -z_top

        cell = openmc.Cell(region=region, fill=materials[0])

        geometry = openmc.Geometry([cell])
        my_materials = openmc.Materials(materials)
        model = openmc.Model(geometry=geometry, materials=my_materials)
        return model

    def cadquery_assembly(self):
        import cadquery as cq

        assembly = cq.Assembly(name="nurbs_truncated_cone")
        frustum = (
            cq.Workplane("XY")
            .transformed(offset=(0, 0, -0.5 * self.height))
            .circle(self.bottom_radius)
            .workplane(offset=self.height)
            .circle(self.top_radius)
            .loft()
        )
        assembly.add(_to_nurbs(frustum.val()))
        return assembly


class NurbsOffsetBlocks(BaseCommonGeometryObject):
    """Two blocks, the upper shifted sideways, with every face a B-spline.

    The upper block sits on the lower one shifted along x and y, so its bottom
    face covers only part of the lower block's top face and each face reaches
    past the other. Converted to B-splines, the two faces are different patches
    of the same plane that meet over part of each. The parts of a real assembly
    whose faces are lofted B-splines touch this way, and an imprint has to find
    the shared region inside two surfaces, rather than recognise one plane.
    Built without the conversion, the same blocks are a control: whatever
    differs between the two is down to the faces being B-splines.

    Args:
        size: edge length of each cube.
        offset: distance the upper block is shifted along x and along y, between
            0 and *size* so that the faces meet over part of each.
    """

    def __init__(self, size=10, offset=5):
        if size <= 0:
            raise ValueError("size must be positive")
        if not 0 < offset < size:
            raise ValueError("offset must lie between 0 and size")
        self.size = size
        self.offset = offset

    def analytic_volumes(self):
        """Exact volume of each block, the cube of its edge length."""
        return (self.size ** 3, self.size ** 3)

    def _csg_model(self, materials):
        import openmc

        s, o = self.size, self.offset
        # The plane the blocks meet on is one surface shared by both cells.
        x0, x1, x2 = openmc.XPlane(0), openmc.XPlane(o), openmc.XPlane(s)
        x3 = openmc.XPlane(s + o)
        y0, y1, y2 = openmc.YPlane(0), openmc.YPlane(o), openmc.YPlane(s)
        y3 = openmc.YPlane(s + o)
        z0, z1, z2 = openmc.ZPlane(0), openmc.ZPlane(s), openmc.ZPlane(2 * s)

        lower = +x0 & -x2 & +y0 & -y2 & +z0 & -z1
        upper = +x1 & -x3 & +y1 & -y3 & +z1 & -z2

        cell1 = openmc.Cell(region=lower, fill=materials[0])
        cell2 = openmc.Cell(region=upper, fill=materials[1])

        geometry = openmc.Geometry([cell1, cell2])
        my_materials = openmc.Materials(materials)
        model = openmc.Model(geometry=geometry, materials=my_materials)
        return model

    def cadquery_assembly(self):
        import cadquery as cq

        s, o = self.size, self.offset
        lower = cq.Workplane("XY").box(s, s, s, centered=False)
        upper = cq.Workplane("XY").box(s, s, s, centered=False).translate((o, o, s))
        assembly = cq.Assembly(name="nurbs_offset_blocks")
        assembly.add(_to_nurbs(lower.val()), name="lower")
        assembly.add(_to_nurbs(upper.val()), name="upper")
        return assembly


class NurbsOffsetSectors(BaseCommonGeometryObject):
    """A quarter cylinder and a quarter shell around it, turned half their angle apart.

    The core is the quarter of a cylinder between 0 and 90 degrees. The shell
    around it has the same height and covers 90 degrees too, but from 45 to 135,
    so the two touch on the cylinder of the core's radius between 45 and 90
    degrees, over half of each curved face. Converted to B-splines, the curved
    faces are rational patches of one cylinder that meet over part of each,
    across the direction their straight lines run in.

    The curved counterpart of :class:`NurbsOffsetBlocks`.

    Args:
        radius: radius of the core, and inner radius of the shell.
        thickness: radial thickness of the shell.
        height: height of both.
    """

    def __init__(self, radius=5, thickness=2, height=10):
        if radius <= 0 or thickness <= 0 or height <= 0:
            raise ValueError("radius, thickness and height must all be positive")
        self.radius = radius
        self.thickness = thickness
        self.height = height

    def analytic_volumes(self):
        """Exact volume of the quarter cylinder and of the quarter shell."""
        r, t, h = self.radius, self.thickness, self.height
        return (
            math.pi * r ** 2 * h / 4,
            math.pi * ((r + t) ** 2 - r ** 2) * h / 4,
        )

    def _csg_model(self, materials):
        import openmc

        r, t, h = self.radius, self.thickness, self.height
        # The cylinder the two meet on is one surface shared by both cells.
        inner = openmc.ZCylinder(r=r)
        outer = openmc.ZCylinder(r=r + t)
        z_bot = openmc.ZPlane(z0=-h / 2)
        z_top = openmc.ZPlane(z0=h / 2)
        x0, y0 = openmc.XPlane(0), openmc.YPlane(0)
        # y - x = 0 and y + x = 0, the planes through the axis at 45 and 135 degrees.
        at_45 = openmc.Plane(a=-1, b=1, c=0, d=0)
        at_135 = openmc.Plane(a=1, b=1, c=0, d=0)

        core = -inner & +x0 & +y0 & +z_bot & -z_top
        shell = +inner & -outer & +at_45 & +at_135 & +z_bot & -z_top

        cell1 = openmc.Cell(region=core, fill=materials[0])
        cell2 = openmc.Cell(region=shell, fill=materials[1])

        geometry = openmc.Geometry([cell1, cell2])
        my_materials = openmc.Materials(materials)
        model = openmc.Model(geometry=geometry, materials=my_materials)
        return model

    def cadquery_assembly(self):
        import cadquery as cq

        r, t, h = self.radius, self.thickness, self.height
        base = cq.Vector(0, 0, -h / 2)
        axis = cq.Vector(0, 0, 1)
        core = cq.Solid.makeCylinder(r, h, base, axis, 90)
        shell = (
            cq.Solid.makeCylinder(r + t, h, base, axis, 90)
            .cut(cq.Solid.makeCylinder(r, h, base, axis, 360))
            .rotate(cq.Vector(0, 0, 0), axis, 45)
        )
        assembly = cq.Assembly(name="nurbs_offset_sectors")
        assembly.add(_to_nurbs(core), name="core")
        assembly.add(_to_nurbs(shell), name="shell")
        return assembly
