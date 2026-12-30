import math

from .utils import BaseCommonGeometryObject


class PinholeDuct(BaseCommonGeometryObject):
    """A pinhole straight through a thick shield, with a detector over its far end.

    The hole is five thousand times narrower than the shield is thick. A mesher
    working to the size of the shield can lose it or turn it into a slit, and the
    volume of the shield would not show it. The transport does: neutrons sent
    down the hole reach the detector only if it is open all the way.

    The Gmsh backend of cad_to_dagmc fails on this model. Its sizes are for the model
    as a whole, too large for the duct. It either stops with an error about duplicate
    triangles or, with some values of ``mesh_algorithm``, writes a mesh with triangles
    across the duct, in which particles are lost. Gmsh itself can mesh the duct when
    ``Mesh.MeshSizeFromCurvature`` is set, which cad_to_dagmc has no argument for.
    """

    def __init__(self, shield_width=50, shield_thickness=50, duct_diameter=0.01,
                 detector_width=10, detector_thickness=2):
        for name, value in (("shield_width", shield_width),
                            ("shield_thickness", shield_thickness),
                            ("duct_diameter", duct_diameter),
                            ("detector_width", detector_width),
                            ("detector_thickness", detector_thickness)):
            if value <= 0:
                raise ValueError(f"{name} must be positive")
        if not duct_diameter < detector_width < shield_width:
            raise ValueError(
                "detector_width must be between duct_diameter and shield_width")
        self.shield_width = shield_width
        self.shield_thickness = shield_thickness
        self.duct_diameter = duct_diameter
        self.detector_width = detector_width
        self.detector_thickness = detector_thickness

    def analytic_volumes(self):
        """Exact volume of the shield, without the duct, and of the detector."""
        duct = math.pi * self.duct_diameter ** 2 / 4
        return (
            (self.shield_width ** 2 - duct) * self.shield_thickness,
            self.detector_width ** 2 * self.detector_thickness,
        )

    def _csg_model(self, materials):
        import openmc

        w, d = self.shield_width / 2, self.detector_width / 2
        shield = openmc.model.RectangularParallelepiped(
            -w, w, -w, w, 0, self.shield_thickness)
        duct = openmc.ZCylinder(r=self.duct_diameter / 2)
        detector = openmc.model.RectangularParallelepiped(
            -d, d, -d, d, self.shield_thickness,
            self.shield_thickness + self.detector_thickness)

        cell1 = openmc.Cell(region=-shield & +duct, fill=materials[0])
        cell2 = openmc.Cell(region=-detector, fill=materials[1])
        cell3 = openmc.Cell(region=-shield & -duct)
        geometry = openmc.Geometry([cell1, cell2, cell3])
        my_materials = openmc.Materials(materials)
        model = openmc.Model(geometry=geometry, materials=my_materials)
        return model

    def cadquery_assembly(self):
        import cadquery as cq

        w, t = self.shield_width, self.shield_thickness
        assembly = cq.Assembly(name="pinhole_duct")
        assembly.add(
            cq.Workplane("XY").box(w, w, t, centered=(True, True, False))
            .cut(cq.Workplane("XY").circle(self.duct_diameter / 2).extrude(t))
        )
        assembly.add(
            cq.Workplane("XY", origin=(0, 0, t)).box(
                self.detector_width, self.detector_width, self.detector_thickness,
                centered=(True, True, False))
        )
        return assembly
