"""Generate PNG preview images for all geometries in the zoo.

Usage:
    python examples/generate_images.py              # generate all
    python examples/generate_images.py Cuboid Sphere # generate specific ones
"""

import sys
import os
import tempfile

import vtk
from cadquery import exporters

from model_benchmark_zoo import (
    Cuboid,
    Sphere,
    NestedSphere,
    RotatedNestedSphere,
    Cylinder,
    ScaledCylinder,
    NestedCylinder,
    TwoTouchingCuboids,
    Circulartorus,
    Nestedtorus,
    Orange,
    ArmouredTorus,
    Ellipticaltorus,
    SimpleTokamak,
    Oktavian,
    Tetrahedral,
    TwoTetrahedrons,
    SphereWithCylindricalHole,
    BoxWithSphericalCavity,
    NotchedBox,
    ThreeTouchingCuboids,
    RotatedTileLayers,
    Hemisphere,
    Pipe,
    TruncatedCone,
    NurbsTruncatedCone,
    NurbsCylinder,
    NurbsOffsetBlocks,
    NurbsOffsetSectors,
    Ellipsoid,
    Hyperboloid,
    Paraboloid,
    EllipticCylinder,
    ThinPlate,
    LargePlanarFace,
    PerforatedPlate,
    PinholeDuct,
    ThinWalledSphere,
    Wedge,
    DihedralWedge,
    Cone,
    ConcentricCylinders,
    TJunction,
    LShaped,
    TShaped,
    CrossShaped,
    MeetingWedges,
    CylinderInBox,
    CylinderTangentToPlate,
    SphereInBox,
    DistantSphereInBox,
    RevolvedSphereInBox,
    PartiallyEmbeddedSphere,
    ChamferedBox,
    FilletedBlock,
    HexagonalPrism,
    RuledTwistedBar,
    Pyramid,
    SteppedCylinder,
    SteppedCorner,
    ThinWalledCylinder,
    ThinWalledBox,
    SphereWithMultipleHoles,
    SphereWithUnequalHoles,
    OverlappingSpheres,
    TangentSpheres,
    NearlyTouchingSpheres,
    ConeTouchingPlate,
    EccentricNestedCylinders,
    CylinderTangentInBore,
    ORingInGroove,
    CrossJunction,
    ToroidalSector,
    PipeElbow,
    FluidFilledPipe,
    SerpentineChannel,
    PebbleBedCell,
    Capsule,
    Ogive,
    AnnularSector,
    TwoAnnularSectors,
    TwoAnnularSectorsPartialArc,
    HexagonalLatticeCell,
    FuelPinCell,
    CubicLattice,
    CladdedPlate,
    DivertorMonoblock,
    BlanketModule,
    ThinGap,
    CylindricalIntersection,

)

# Each entry: (class, output_filename, camera_kwargs)
# camera_kwargs: position, focal_point, view_up, dolly, and colors to use instead of COLORS
GEOMETRIES = {
    "Cuboid": (
        Cuboid,
        "cuboid.png",
        {"position": (15, 20, 12), "dolly": 0.95},
    ),
    "Sphere": (
        Sphere,
        "sphere.png",
        {"position": (15, 20, 12), "dolly": 0.95},
    ),
    "NestedSphere": (
        NestedSphere,
        "nestedsphere.png",
        {"position": (15, 20, 12), "dolly": 0.95},
    ),
    "RotatedNestedSphere": (
        RotatedNestedSphere,
        "rotated_nested_sphere.png",
        {"position": (15, 20, 12), "dolly": 0.95},
    ),
    "Cylinder": (
        Cylinder,
        "cylinder.png",
        {"position": (5, 15, 25), "dolly": 0.95},
    ),
    "ScaledCylinder": (
        ScaledCylinder,
        "scaled_cylinder.png",
        {"position": (12, 18, 15), "dolly": 0.95},
    ),
    "NestedCylinder": (
        NestedCylinder,
        "nestedcylinder.png",
        {"position": (15, 20, 18), "dolly": 0.95},
    ),
    "TwoTouchingCuboids": (
        TwoTouchingCuboids,
        "two_touching_cuboids.png",
        {"position": (15, 20, 12), "dolly": 0.95},
    ),
    "Circulartorus": (
        Circulartorus,
        "circulartorus.png",
        {"position": (15, 20, 12), "dolly": 1.3},
    ),
    "Nestedtorus": (
        Nestedtorus,
        "nestedtorus.png",
        {"position": (15, 20, 12), "dolly": 0.95},
    ),
    "ArmouredTorus": (
        ArmouredTorus,
        "armoured_torus.png",
        {"position": (50, 60, 50), "dolly": 0.95},
    ),
    "Orange": (
        Orange,
        "orange.png",
        {
            "position": (8, 12, 20),
            "dolly": 1.5,
            "colors": [(1.0, 0.65, 0.15), (1.0, 0.5, 0.05)] * 5 + [(1.0, 0.75, 0.4)],
        },
    ),
    "Ellipticaltorus": (
        Ellipticaltorus,
        "ellipticaltorus.png",
        {"position": (15, 20, 12), "dolly": 1.3},
    ),
    "SimpleTokamak": (
        SimpleTokamak,
        "simpletokamak.png",
        {"position": (800, 600, 500), "dolly": 0.95},
    ),
    "Oktavian": (
        Oktavian,
        "oktavian.png",
        {"position": (25, 30, 20), "view_up": (-1, 0.6, 0), "dolly": 1.3},
    ),
    "Tetrahedral": (
        Tetrahedral,
        "tetrahedral.png",
        {"position": (2, 3, 2), "dolly": 0.95},
    ),
    "TwoTetrahedrons": (
        TwoTetrahedrons,
        "two_tetrahedrons.png",
        {"position": (2, 3, 2), "dolly": 0.95},
    ),
    "SphereWithCylindricalHole": (
        SphereWithCylindricalHole,
        "sphere_with_cylindrical_hole.png",
        {"position": (5, 15, 25), "dolly": 0.95},
    ),
    "BoxWithSphericalCavity": (
        BoxWithSphericalCavity,
        "box_with_spherical_cavity.png",
        {"position": (15, 20, 12), "dolly": 0.95},
    ),
    "NotchedBox": (
        NotchedBox,
        "notched_box.png",
        {"position": (15, -12, 18), "dolly": 0.95},
    ),
    "ThreeTouchingCuboids": (
        ThreeTouchingCuboids,
        "three_touching_cuboids.png",
        {"position": (15, -12, 18), "dolly": 0.95},
    ),
    "RotatedTileLayers": (
        RotatedTileLayers,
        "rotated_tile_layers.png",
        {"position": (12, 16, 16), "dolly": 0.95},
    ),
    "Hemisphere": (
        Hemisphere,
        "hemisphere.png",
        {"position": (15, 20, 8), "dolly": 0.95},
    ),
    "Pipe": (
        Pipe,
        "pipe.png",
        {"position": (8, 12, 20), "dolly": 0.95},
    ),
    "TruncatedCone": (
        TruncatedCone,
        "truncated_cone.png",
        {"position": (10, 15, 8), "dolly": 0.95},
    ),
    "NurbsTruncatedCone": (
        NurbsTruncatedCone,
        "nurbs_truncated_cone.png",
        {"position": (10, 15, 8), "dolly": 0.95},
    ),
    "NurbsCylinder": (
        NurbsCylinder,
        "nurbs_cylinder.png",
        {"position": (12, 18, 15), "dolly": 0.95},
    ),
    "NurbsOffsetBlocks": (
        NurbsOffsetBlocks,
        "nurbs_offset_blocks.png",
        {"position": (40, 25, 30), "focal_point": (7.5, 7.5, 10), "dolly": 0.95},
    ),
    "NurbsOffsetSectors": (
        NurbsOffsetSectors,
        "nurbs_offset_sectors.png",
        {"position": (12, 18, 15), "dolly": 0.95},
    ),
    "Ellipsoid": (
        Ellipsoid,
        "ellipsoid.png",
        {"position": (15, 20, 8), "dolly": 0.95},
    ),
    "Hyperboloid": (
        Hyperboloid,
        "hyperboloid.png",
        {"position": (10, 15, 8), "dolly": 0.95},
    ),
    "Paraboloid": (
        Paraboloid,
        "paraboloid.png",
        {"position": (15, 15, 12), "dolly": 0.95},
    ),
    "EllipticCylinder": (
        EllipticCylinder,
        "elliptic_cylinder.png",
        {"position": (12, 18, 15), "dolly": 0.95},
    ),
    "ThinPlate": (
        ThinPlate,
        "thin_plate.png",
        {"position": (15, 20, 8), "dolly": 0.95},
    ),
    "LargePlanarFace": (
        LargePlanarFace,
        "large_planar_face.png",
        {"position": (60, 80, 45), "dolly": 0.95},
    ),
    "PerforatedPlate": (
        PerforatedPlate,
        "perforated_plate.png",
        {"position": (12, 18, 28), "dolly": 0.95},
    ),
    "PinholeDuct": (
        PinholeDuct,
        "pinhole_duct.png",
        {"position": (60, 80, 70), "dolly": 0.95},
    ),
    "ThinWalledSphere": (
        ThinWalledSphere,
        "thin_walled_sphere.png",
        {"position": (15, 20, 12), "dolly": 0.95},
    ),
    "Wedge": (
        Wedge,
        "wedge.png",
        {"position": (10, 15, 12), "dolly": 0.95},
    ),
    "DihedralWedge": (
        DihedralWedge,
        "dihedral_wedge.png",
        {"position": (16, 10, 18), "view_up": (0, 1, 0), "dolly": 0.95},
    ),
    "Cone": (
        Cone,
        "cone.png",
        {"position": (10, 15, 8), "dolly": 0.95},
    ),
    "ConcentricCylinders": (
        ConcentricCylinders,
        "concentric_cylinders.png",
        {"position": (15, 20, 18), "dolly": 0.95},
    ),
    "MeetingWedges": (
        MeetingWedges,
        "meeting_wedges.png",
        {"position": (10, 14, 16), "dolly": 0.95},
    ),
    "TJunction": (
        TJunction,
        "t_junction.png",
        {"position": (20, 25, 15), "dolly": 0.95},
    ),
    "LShaped": (
        LShaped,
        "l_shaped.png",
        {"position": (15, -12, 18), "dolly": 0.95},
    ),
    "TShaped": (
        TShaped,
        "t_shaped.png",
        {"position": (15, -12, 18), "dolly": 0.95},
    ),
    "CrossShaped": (
        CrossShaped,
        "cross_shaped.png",
        {"position": (15, -12, 18), "dolly": 0.95},
    ),
    "CylinderInBox": (
        CylinderInBox,
        "cylinder_in_box.png",
        {"position": (15, 20, 12), "dolly": 0.95},
    ),
    "CylinderTangentToPlate": (
        CylinderTangentToPlate,
        "cylinder_tangent_to_plate.png",
        {"position": (24, 26, 14), "dolly": 0.9},
    ),
    "SphereInBox": (
        SphereInBox,
        "sphere_in_box.png",
        {"position": (15, 20, 12), "dolly": 0.95},
    ),
    "DistantSphereInBox": (
        DistantSphereInBox,
        "distant_sphere_in_box.png",
        {"position": (10015, 10020, 10012), "dolly": 0.95},
    ),
    "RevolvedSphereInBox": (
        RevolvedSphereInBox,
        "revolved_sphere_in_box.png",
        {"position": (15, 20, 12), "dolly": 0.95},
    ),
    "PartiallyEmbeddedSphere": (
        PartiallyEmbeddedSphere,
        "partially_embedded_sphere.png",
        {"position": (15, 20, 12), "dolly": 0.95},
    ),
    "ChamferedBox": (
        ChamferedBox,
        "chamfered_box.png",
        {"position": (15, 20, 12), "dolly": 0.95},
    ),
    "FilletedBlock": (
        FilletedBlock,
        "filleted_block.png",
        {"position": (15, 20, 12), "dolly": 0.95},
    ),
    "HexagonalPrism": (
        HexagonalPrism,
        "hexagonal_prism.png",
        {"position": (10, 15, 12), "dolly": 0.95},
    ),
    "RuledTwistedBar": (
        RuledTwistedBar,
        "ruled_twisted_bar.png",
        {"position": (40, 30, 35), "dolly": 0.95},
    ),
    "Pyramid": (
        Pyramid,
        "pyramid.png",
        {"position": (15, 20, 12), "dolly": 0.95},
    ),
    "SteppedCylinder": (
        SteppedCylinder,
        "stepped_cylinder.png",
        {"position": (12, 18, 20), "dolly": 0.95},
    ),
    "SteppedCorner": (
        SteppedCorner,
        "stepped_corner.png",
        {"position": (18, -14, 16), "dolly": 0.95},
    ),
    "ThinWalledCylinder": (
        ThinWalledCylinder,
        "thin_walled_cylinder.png",
        {"position": (8, 12, 20), "dolly": 0.95},
    ),
    "ThinWalledBox": (
        ThinWalledBox,
        "thin_walled_box.png",
        {"position": (15, 20, 12), "dolly": 0.95},
    ),
    "SphereWithMultipleHoles": (
        SphereWithMultipleHoles,
        "sphere_with_multiple_holes.png",
        {"position": (5, 15, 25), "dolly": 0.95},
    ),
    "SphereWithUnequalHoles": (
        SphereWithUnequalHoles,
        "sphere_with_unequal_holes.png",
        {"position": (20, 5, 20), "dolly": 0.95},
    ),
    "NearlyTouchingSpheres": (
        NearlyTouchingSpheres,
        "nearly_touching_spheres.png",
        {"position": (20, 12, 4), "dolly": 0.95},
    ),
    "OverlappingSpheres": (
        OverlappingSpheres,
        "overlapping_spheres.png",
        {"position": (15, 20, 12), "dolly": 0.95},
    ),
    "TangentSpheres": (
        TangentSpheres,
        "tangent_spheres.png",
        {"position": (0, 35, 12), "view_up": (0, 0, 1), "dolly": 0.95},
    ),
    "ConeTouchingPlate": (
        ConeTouchingPlate,
        "cone_touching_plate.png",
        {"position": (18, 22, 12), "dolly": 0.95},
    ),
    "EccentricNestedCylinders": (
        EccentricNestedCylinders,
        "eccentric_nested_cylinders.png",
        {"position": (15, 20, 18), "dolly": 0.95},
    ),
    "CylinderTangentInBore": (
        CylinderTangentInBore,
        "cylinder_tangent_in_bore.png",
        {"position": (12, 16, 22), "dolly": 0.9},
    ),
    "ORingInGroove": (
        ORingInGroove,
        "o_ring_in_groove.png",
        {"position": (14, 20, 16), "dolly": 1.2},
    ),
    "CrossJunction": (
        CrossJunction,
        "cross_junction.png",
        {"position": (15, -12, 18), "dolly": 0.95},
    ),
    "ToroidalSector": (
        ToroidalSector,
        "toroidal_sector.png",
        {"position": (15, 20, 20), "dolly": 0.95},
    ),
    "PipeElbow": (
        PipeElbow,
        "pipe_elbow.png",
        {"position": (15, 20, 20), "dolly": 0.95},
    ),
    "FluidFilledPipe": (
        FluidFilledPipe,
        "fluid_filled_pipe.png",
        {"position": (100, 60, 30), "view_up": (0, 0, 1), "dolly": 0.95},
    ),
    "SerpentineChannel": (
        SerpentineChannel,
        "serpentine_channel.png",
        {"position": (12, -18, 25), "dolly": 0.95},
    ),
    "PebbleBedCell": (
        PebbleBedCell,
        "pebble_bed_cell.png",
        {"position": (25, 30, 20), "dolly": 0.95},
    ),
    "Capsule": (
        Capsule,
        "capsule.png",
        {"position": (10, 15, 20), "dolly": 0.95},
    ),
    "Ogive": (
        Ogive,
        "ogive.png",
        {"position": (10, 15, 12), "dolly": 0.95},
    ),
    "AnnularSector": (
        AnnularSector,
        "annular_sector.png",
        {"position": (10, 10, 12), "dolly": 0.95},
    ),
    "TwoAnnularSectors": (
        TwoAnnularSectors,
        "two_annular_sectors.png",
        {"position": (24, 20, 16), "dolly": 0.85},
    ),
    "TwoAnnularSectorsPartialArc": (
        TwoAnnularSectorsPartialArc,
        "two_annular_sectors_partial_arc.png",
        {"position": (24, 20, 16), "dolly": 0.85},
    ),
    "HexagonalLatticeCell": (
        HexagonalLatticeCell,
        "hexagonal_lattice_cell.png",
        {"position": (10, 15, 12), "dolly": 0.95},
    ),
    "FuelPinCell": (
        FuelPinCell,
        "fuel_pin_cell.png",
        {"position": (5, 8, 12), "dolly": 0.95},
    ),
    "CubicLattice": (
        CubicLattice,
        "cubic_lattice.png",
        {"position": (25, 30, 20), "dolly": 0.95},
    ),
    "CladdedPlate": (
        CladdedPlate,
        "cladded_plate.png",
        {"position": (25, 30, 12), "dolly": 0.95},
    ),
    "DivertorMonoblock": (
        DivertorMonoblock,
        "divertor_monoblock.png",
        {"position": (25, 20, 30), "dolly": 0.95},
    ),
    "BlanketModule": (
        BlanketModule,
        "blanket_module.png",
        {"position": (40, 30, 35), "dolly": 0.95},
    ),
    "ThinGap": (
        ThinGap,
        "thin_gap.png",
        {"position": (15, 20, 12), "dolly": 0.95},
    ),
    "CylindricalIntersection": (
        CylindricalIntersection,
        "cylindrical_intersection.png",
        {"position": (15, 20, 15), "dolly": 0.95},
    ),
}

# Colors cycled for multi-part assemblies
COLORS = [
    (0.4, 0.6, 0.9),
    (0.9, 0.5, 0.3),
    (0.3, 0.8, 0.4),
    (0.8, 0.3, 0.7),
    (0.9, 0.8, 0.2),
    (0.3, 0.7, 0.8),
]


def get_assembly_shapes(assembly):
    """Extract individual Shape objects from a CadQuery Assembly."""
    shapes = []
    for name, obj in assembly.objects.items():
        if hasattr(obj, "shapes") and obj.shapes:
            for shape in obj.shapes:
                shapes.append(shape)
        elif hasattr(obj, "obj") and obj.obj is not None:
            shapes.append(obj.obj)
    return shapes


def shape_to_actor(shape, color, opacity=0.85):
    """Convert a CadQuery shape to a VTK actor via VTP export."""
    with tempfile.NamedTemporaryFile(suffix=".vtp", delete=False) as f:
        tmpfile = f.name

    try:
        # fine enough that curved edges look smooth at full size
        tolerance = 2e-4 * shape.BoundingBox().DiagonalLength
        exporters.exportVTP(
            shape, tmpfile, tolerance=tolerance, angularTolerance=0.05
        )

        reader = vtk.vtkXMLPolyDataReader()
        reader.SetFileName(tmpfile)
        reader.Update()

        mapper = vtk.vtkPolyDataMapper()
        mapper.SetInputConnection(reader.GetOutputPort())

        actor = vtk.vtkActor()
        actor.SetMapper(mapper)
        actor.GetProperty().SetColor(*color)
        actor.GetProperty().SetOpacity(opacity)
        actor.GetProperty().SetLineWidth(4)
        return actor
    finally:
        os.remove(tmpfile)


def render_png(actors, output_path, camera_kwargs, size=(1600, 1600)):
    """Render a list of VTK actors to a PNG file."""
    renderer = vtk.vtkRenderer()
    for actor in actors:
        renderer.AddActor(actor)
    renderer.SetBackground(1, 1, 1)

    cam = renderer.GetActiveCamera()
    pos = camera_kwargs.get("position", (15, 20, 12))
    focal = camera_kwargs.get("focal_point", (0, 0, 0))
    up = camera_kwargs.get("view_up", (0, 0, 1))
    dolly = camera_kwargs.get("dolly", 0.95)

    cam.SetPosition(*pos)
    cam.SetFocalPoint(*focal)
    cam.SetViewUp(*up)
    renderer.ResetCamera()
    cam.Dolly(dolly)
    renderer.ResetCameraClippingRange()

    render_window = vtk.vtkRenderWindow()
    render_window.SetOffScreenRendering(1)
    render_window.SetMultiSamples(8)
    render_window.SetSize(*size)
    render_window.AddRenderer(renderer)
    render_window.Render()

    window_to_image = vtk.vtkWindowToImageFilter()
    window_to_image.SetInput(render_window)
    window_to_image.Update()

    writer = vtk.vtkPNGWriter()
    writer.SetFileName(output_path)
    writer.SetInputConnection(window_to_image.GetOutputPort())
    writer.Write()


def generate_image(name, geometry_cls, filename, camera_kwargs, output_dir):
    """Generate a PNG image for a single geometry."""
    print(f"Generating {name}...", end=" ", flush=True)

    try:
        obj = geometry_cls()
        assembly = obj.cadquery_assembly()
    except Exception as e:
        print(f"FAILED to build geometry: {e}")
        return False

    # Extract shapes from the assembly
    # Assembly children can be Workplane (call .val()), Solid/Compound (use directly), or None (root node, skip)
    shapes = []
    for child in assembly.objects.values():
        if not hasattr(child, "obj") or child.obj is None:
            continue
        obj = child.obj
        if hasattr(obj, "val"):
            # Workplane -> extract the underlying Shape
            shapes.append(obj.val())
        else:
            # Solid, Compound, or other Shape subclass
            shapes.append(obj)

    if not shapes:
        print("FAILED: no shapes extracted from assembly")
        return False

    colors = camera_kwargs.get("colors", COLORS)
    actors = []
    for i, shape in enumerate(shapes):
        color = colors[i % len(colors)]
        try:
            actor = shape_to_actor(shape, color)
            actors.append(actor)
        except Exception as e:
            print(f"FAILED to convert shape {i}: {e}")
            return False

    output_path = os.path.join(output_dir, filename)
    try:
        render_png(actors, output_path, camera_kwargs)
    except Exception as e:
        print(f"FAILED to render: {e}")
        return False

    print(f"OK -> {output_path}")
    return True


def main():
    output_dir = os.path.join(os.path.dirname(__file__), '..', 'images')

    # If specific names given on CLI, only generate those
    requested = sys.argv[1:]
    if requested:
        entries = {k: v for k, v in GEOMETRIES.items() if k in requested}
        not_found = set(requested) - set(entries.keys())
        if not_found:
            print(f"Unknown geometries: {', '.join(not_found)}")
            print(f"Available: {', '.join(GEOMETRIES.keys())}")
            sys.exit(1)
    else:
        entries = GEOMETRIES

    successes = 0
    failures = 0
    for name, (cls, filename, cam_kwargs) in entries.items():
        ok = generate_image(name, cls, filename, cam_kwargs, output_dir)
        if ok:
            successes += 1
        else:
            failures += 1

    print(f"\nDone: {successes} generated, {failures} failed")


if __name__ == "__main__":
    main()
