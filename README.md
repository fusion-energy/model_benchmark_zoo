[![cad to dagmc](https://github.com/fusion-energy/model_benchmark_zoo/actions/workflows/ci_cad_to_dagmc.yml/badge.svg)](https://github.com/fusion-energy/model_benchmark_zoo/actions/workflows/ci_cad_to_dagmc.yml)
[![cad to openmc](https://github.com/fusion-energy/model_benchmark_zoo/actions/workflows/ci_cad_to_openmc.yml/badge.svg)](https://github.com/fusion-energy/model_benchmark_zoo/actions/workflows/ci_cad_to_openmc.yml)

# A collection of CAD and equivalent Constructive Solid Geometry (CSG) geometries

This is a unique set of CAD geometries with corresponding Constructive Solid Geometry (CSG).
The intended use is for particle transport computational benchmarks.
The collection of geometries provides particle transport codes an opportunity to verify particle transport is the same with both geometry types.

This benchmark is invaluable if you want to test that a particle transport code gets the same results in CSG and CAD geometry transport as it provides geometries that:
- cover all standard CSG surface types
    - planes
    - spheres
    - cylinders
    - tori
    - cones
    - general quadratics
- cover contacting and non-contacting geometries (to test imprint and merging)
- cover single and multibody geometries
- models are parametric so can easily be changed for parameter studies

I originally made this repository as there was no other comparison of CSG geometry with [DAGMC](https://github.com/svalinn/DAGMC/) geometry available and I wanted to verify the level of surface discretisation that was needed to provide accurate results.

The repository then grew into a way to test my DAGMC geometry making package [cad-to-dagmc](https://github.com/fusion-energy/cad_to_dagmc). Later on tests for [cad-to-openmc](https://github.com/openmsr/CAD_to_OpenMC) which is another geometry making package were also added.

The models have also been used to test [transport-mesher](https://github.com/fusion-energy/transport-mesher), the mesher that cad-to-dagmc uses by default, and [YAMC](https://github.com/fusion-energy/yamc-and-yani), a Monte Carlo transport code.

## Models

The table below lists every model with details of each model. The combined collection covers a significant number of CAD meshing challenges, but feel free to make a pull request if there are more edge cases to cover. Models are listed roughly from the hardest to mesh to the easiest.
  
| Model | Description | Materials | Meshing challenge |
|---|---|---|---|
| <p align="center"><img src="images/serpentine_channel.png" alt="Serpentine channel" width="225"></p> | Serpentine channel | 2 | One long, thin solid of cylinders and half tori joined tangentially, its whole wall shared with the block around it |
| <p align="center"><img src="images/armoured_torus.png" alt="Armoured torus" width="225"></p> | Armoured torus | 2 | Doubly curved layer a hundred times thinner than its minor radius (0.1 to 10); facets sized by the radius alone sag right through it |
| <p align="center"><img src="images/orange.png" alt="Orange" width="225"></p> | Orange | 2 | Ten segments that narrow to a point at each end of the axis they share, inside a thin peel that touches all of them |
| <p align="center"><img src="images/blanket_module.png" alt="Blanket module" width="225"></p> | Blanket module | 3 | Nested box shells with cylindrical coolant channel; multi-body imprint of curved and planar regions |
| <p align="center"><img src="images/nestedtorus.png" width="225"></p> | Nested tori | 4 | Double curvature with concentric toroidal shells requiring imprint and merge |
| <p align="center"><img src="images/fluid_filled_pipe.png" alt="Fluid filled pipe" width="225"></p> | Fluid filled pipe | 2 | Long, thin-walled pipe (400:1 length to wall) and the fluid in it; tetrahedra in the wall need the bore refined, and the fluid has to share that refinement |
| <p align="center"><img src="images/cylinder_tangent_in_bore.png" alt="Cylinder tangent in bore" width="225"></p> | Cylinder tangent in bore | 2 | Rod touching a bore from the inside; the void closes into a cusp either side of the contact rather than opening out |
| <p align="center"><img src="images/o_ring_in_groove.png" alt="O-ring in a groove" width="225"></p> | O-ring in a groove | 2 | A torus touching the floor, the lid and both walls of its groove along a whole circle each; the space between them closes to nothing at all four |
| <p align="center"><img src="images/cone_touching_plate.png" alt="Cone touching plate" width="225"></p> | Cone touching plate | 2 | Two solids sharing one point, the apex of a cone, in the middle of a planar face that has no vertex there |
| <p align="center"><img src="images/tangent_spheres.png" alt="Tangent spheres" width="225"></p> | Tangent spheres | 2 | Two spheres touching at a single point; zero dihedral angle at the contact, which faceting cannot reproduce |
| <p align="center"><img src="images/nearly_touching_spheres.png" alt="Nearly touching spheres" width="225"></p> | Nearly touching spheres | 2 | Vertices of two separate solids a hundred thousandth of their size apart; a loose tolerance joins them |
| <p align="center"><img src="images/cylinder_tangent_to_plate.png" alt="Cylinder tangent to plate" width="225"></p> | Cylinder tangent to plate | 2 | Curved surface touching a flat face along a line; zero dihedral angle where a chord-refined face meets a minimally triangulated one |
| <p align="center"><img src="images/nurbs_offset_sectors.png" alt="NURBS offset sectors" width="225"></p> | NURBS offset sectors | 2 | A quarter cylinder and a quarter shell turned 45 degrees from it, every face a B-spline, so their curved faces overlap over part of each |
| <p align="center"><img src="images/simpletokamak.png" width="225"></p> | Simplified tokamak | 2 | Multi-body with nested curved shells and cylindrical penetration |
| <p align="center"><img src="images/oktavian.png" width="225"></p> | Oktavian sphere | 2 | Nested spherical and cylindrical regions with complex boolean intersections |
| <p align="center"><img src="images/cubic_lattice.png" alt="Cubic lattice" width="225"></p> | Cubic lattice | 2 | Eight-sphere 2×2×2 array in a cube; multi-body curved-to-planar imprinting at 8 locations |
| <p align="center"><img src="images/pebble_bed_cell.png" alt="Pebble bed cell" width="225"></p> | Pebble bed cell | 4 | Multiple spheres inside a box; multi-body curved-to-planar imprinting with N pebbles |
| <p align="center"><img src="images/rotated_tile_layers.png" alt="Rotated tile layers" width="225"></p> | Rotated tile layers | 2 | Eighteen solids whose joints cross; contact faces are cut into pieces with corners where no solid has a vertex |
| <p align="center"><img src="images/partially_embedded_sphere.png" alt="Partially embedded sphere" width="225"></p> | Partially embedded sphere | 2 | Sphere resting in a dimple on a flat box face; the shared curved interface terminates in a circle lying exactly in a planar face |
| <p align="center"><img src="images/two_annular_sectors_partial_arc.png" alt="Two annular sectors with a partial arc" width="225"></p> | Two annular sectors, partial arc | 2 | Partial contact on a curved surface where the patch is strictly interior to the larger face in both the axial and angular directions |
| <p align="center"><img src="images/meeting_wedges.png" alt="Meeting wedges" width="225"></p> | Meeting wedges | 2 | Twelve solids sharing one edge, the axis they all meet along; every one of them has to divide it the same way |
| <p align="center"><img src="images/nurbs_offset_blocks.png" alt="NURBS offset blocks" width="225"></p> | NURBS offset blocks | 2 | Two blocks with every face a B-spline, the upper shifted sideways so the two faces they meet on overlap over part of each |
| <p align="center"><img src="images/distant_sphere_in_box.png" alt="Distant sphere in box" width="225"></p> | Distant sphere in box | 2 | Coordinates a thousand times the size of the model; fixed tolerances and single precision lose its details |
| <p align="center"><img src="images/rotated_nested_sphere.png" alt="Rotated nested sphere" width="225"></p> | Rotated nested sphere | 2 | Nested sphere with the shell rotated so the poles and seams of the shared spherical face do not line up; imprint leaves the other seam as internal edges on the shared face |
| <p align="center"><img src="images/revolved_sphere_in_box.png" alt="Revolved sphere in box" width="225"></p> | Revolved sphere in box | 2 | Sphere revolved about x filling a cavity cut with poles on z; misaligned poles and seams on the shared spherical face |
| <p align="center"><img src="images/overlapping_spheres.png" alt="Overlapping spheres" width="225"></p> | Overlapping spheres | 2 | Lens-shaped curved intersection seam between two partially overlapping spheres |
| <p align="center"><img src="images/sphere_with_unequal_holes.png" alt="Sphere with unequal holes" width="225"></p> | Sphere with unequal holes | 1 | Two crossing bores of nearly equal radius; their walls almost touch along the seam, leaving long, thin triangles close together that a tetrahedral mesh struggles to recover |
| <p align="center"><img src="images/perforated_plate.png" alt="Perforated plate" width="225"></p> | Perforated plate | 1 | Planar faces with a hundred inner loops each and narrow ligaments between them |
| <p align="center"><img src="images/filleted_block.png" alt="Filleted block" width="225"></p> | Filleted block | 1 | Sliver of a curved face (200:1 length to radius) between two large planar ones; steep grading |
| <p align="center"><img src="images/pinhole_duct.png" alt="Pinhole duct" width="225"></p> | Pinhole duct | 2 | A hole five thousand times narrower than the shield is thick; steep grading, and a beam down the hole shows whether it is open. **Fails with the Gmsh backend of cad-to-dagmc**, which cannot refine the hole alone |
| <p align="center"><img src="images/dihedral_wedge.png" alt="Dihedral wedge" width="225"></p> | Dihedral wedge | 1 | Two planar faces meeting at a chosen dihedral angle (5 degrees by default); small input angles are the standard reason a conforming tet mesher fails to terminate |
| <p align="center"><img src="images/ruled_twisted_bar.png" alt="Ruled twisted bar" width="225"></p> | Ruled twisted bar | 1 | Four saddle shaped faces (hyperbolic paraboloids), each bounded by straight edges alone; a face sized by its edges comes out as two flat triangles |
| <p align="center"><img src="images/sphere_with_multiple_holes.png" alt="Sphere with multiple holes" width="225"></p> | Sphere with multiple holes | 1 | Three orthogonal cylindrical booleans on a sphere; intersecting seam edges at hole crossings |
| <p align="center"><img src="images/eccentric_nested_cylinders.png" alt="Eccentric nested cylinders" width="225"></p> | Eccentric nested cylinders | 2 | Non-concentric annular gap; varying thin-wall thickness around the circumference |
| <p align="center"><img src="images/two_annular_sectors.png" alt="Two annular sectors" width="225"></p> | Two annular sectors | 2 | Partial contact on a curved surface; the shorter outer sector spans the full arc so the imprint edges reach the face boundary |
| <p align="center"><img src="images/divertor_monoblock.png" alt="Divertor monoblock" width="225"></p> | Divertor monoblock | 2 | Rectangular block with annular pipe bore; curved-to-planar boolean and thin-walled annulus |
| <p align="center"><img src="images/fuel_pin_cell.png" alt="Fuel pin cell" width="225"></p> | Fuel pin cell | 3 | Concentric fuel/clad cylinders in a square cell; curved-to-planar imprinting at cylinder-box interface |
| <p align="center"><img src="images/hexagonal_lattice_cell.png" alt="Hexagonal lattice cell" width="225"></p> | Hexagonal lattice cell | 2 | Cylindrical pin inside hexagonal prism; curved-to-planar imprint at 120-degree face junctions |
| <p align="center"><img src="images/concentric_cylinders.png" alt="Concentric cylinders" width="225"></p> | Concentric cylinders | 3 | Three nested cylindrical shells; multi-region imprint and merge on curved interfaces |
| <p align="center"><img src="images/cylinder_in_box.png" alt="Cylinder in box" width="225"></p> | Cylinder in box | 2 | Curved surface tangent to flat faces; cylindrical-to-planar imprinting along tangent lines |
| <p align="center"><img src="images/nestedsphere.png" width="225"></p> | Nested sphere | 2 | Concentric curved shells requiring conformal surface meshes at the shared interface |
| <p align="center"><img src="images/sphere_in_box.png" alt="Sphere in box" width="225"></p> | Sphere in box | 2 | Curved surface enclosed in rectilinear body; pebble-in-moderator case |
| <p align="center"><img src="images/cylindrical_intersection.png" alt="Cylindrical intersection" width="225"></p> | Cylindrical intersection | 1 | Two perpendicular fused cylinders; curved-to-curved boolean with saddle-shaped intersection seam |
| <p align="center"><img src="images/pipe_elbow.png" alt="Pipe elbow" width="225"></p> | Pipe elbow | 1 | Hollow toroidal section; double curvature with thin annular wall and cut-plane end faces |
| <p align="center"><img src="images/thin_walled_sphere.png" alt="Thin-walled sphere" width="225"></p> | Thin-walled sphere | 1 | Curved thin shell; element quality in narrow gap between two concentric curved surfaces |
| <p align="center"><img src="images/thin_walled_cylinder.png" alt="Thin-walled cylinder" width="225"></p> | Thin-walled cylinder | 1 | Cylindrical thin shell; element quality in narrow annular gap between concentric surfaces |
| <p align="center"><img src="images/toroidal_sector.png" alt="Toroidal sector" width="225"></p> | Toroidal sector | 1 | Partial torus arc with open cut faces; double curvature meeting flat end planes |
| <p align="center"><img src="images/ellipticaltorus.png" width="225"></p> | Elliptical torus | 1 | Non-uniform curvature from elliptical cross-section on a toroidal path |
| <p align="center"><img src="images/circulartorus.png" width="225"></p> | Circular torus | 1 | Genus-1 topology with double curvature and saddle-point regions |
| <p align="center"><img src="images/sphere_with_cylindrical_hole.png" width="225"></p> | Sphere with cylindrical hole | 1 | Curved-to-curved boolean intersection producing saddle-shaped seam edges |
| <p align="center"><img src="images/box_with_spherical_cavity.png" width="225"></p> | Box with spherical cavity | 1 | Flat-to-curved boolean intersection; sharp curvature transition at cavity edge |
| <p align="center"><img src="images/notched_box.png" alt="Notched box" width="225"></p> | Notched box | 1 | Open rectangular pocket; eight re-entrant edges in three directions meeting at four re-entrant vertices, and an opening strictly interior to the face it is cut from |
| <p align="center"><img src="images/thin_walled_box.png" alt="Thin-walled box" width="225"></p> | Thin-walled box | 1 | Planar thin shell (50:1 span to wall); walls carry no curvature to be refined by, unlike the curved shells, and enclose a cavity |
| <p align="center"><img src="images/hyperboloid.png" alt="Hyperboloid" width="225"></p> | Hyperboloid | 1 | Negative Gaussian curvature surface; concave and convex directions simultaneously |
| <p align="center"><img src="images/nestedcylinder.png" width="225"></p> | Nested cylinders | 2 | Concentric cylindrical shells; conformal meshing at shared curved interfaces |
| <p align="center"><img src="images/stepped_cylinder.png" alt="Stepped cylinder" width="225"></p> | Stepped cylinder | 2 | Abrupt radius change at step; imprinting of a contact patch strictly interior to the larger face |
| <p align="center"><img src="images/thin_gap.png" alt="Thin gap" width="225"></p> | Thin gap | 2 | Two cuboids separated by narrow void gap; thin-slit meshing and streaming path fidelity |
| <p align="center"><img src="images/large_planar_face.png" alt="Large planar face" width="225"></p> | Large planar face | 1 | Flat faces spanning 100 target edge lengths; a planar face has no curvature to size triangles by, so it is triangulated as coarsely as its boundary allows however fine an edge length is requested |
| <p align="center"><img src="images/thin_plate.png" alt="Thin plate" width="225"></p> | Thin plate | 1 | High aspect ratio (20:1); thin-wall volume meshing with very few layers through thickness |
| <p align="center"><img src="images/cross_junction.png" alt="Cross junction" width="225"></p> | Cross junction | 2 | Four-way body contact; non-coincident face imprinting at 4 re-entrant corners |
| <p align="center"><img src="images/t_junction.png" alt="T-junction" width="225"></p> | T-junction | 2 | Right-angle body contact; non-coincident face imprinting at a partial shared surface |
| <p align="center"><img src="images/three_touching_cuboids.png" width="225"></p> | Three touching cuboids | 3 | Multi-body imprinting at T-shaped shared faces; triple-edge junction |
| <p align="center"><img src="images/cladded_plate.png" alt="Cladded plate" width="225"></p> | Cladded plate | 3 | Three-layer planar sandwich; multi-body conformal meshing at shared flat interfaces |
| <p align="center"><img src="images/two_tetrahedrons.png" width="225"></p> | Two tetrahedrons in contact | 2 | Shared triangular face with acute dihedral angles at all edges |
| <p align="center"><img src="images/two_touching_cuboids.png" width="225"></p> | Two touching cuboids | 2 | Shared planar face imprinting between two bodies |
| <p align="center"><img src="images/nurbs_truncated_cone.png" alt="NURBS truncated cone" width="225"></p> | NURBS truncated cone | 1 | Lofted frustum kept as a rational B-spline surface rather than the cone OCCT recognises it to be; the loft is between two different cross-sections |
| <p align="center"><img src="images/nurbs_cylinder.png" alt="NURBS cylinder" width="225"></p> | NURBS cylinder | 1 | Same shape as the cylinder but with every face a B-spline; the control for whether a NURBS input meshes worse than an analytic one |
| <p align="center"><img src="images/capsule.png" alt="Capsule" width="225"></p> | Capsule | 1 | Cylinder with hemispherical end caps; curved-to-curved tangent join at cap-barrel seam |
| <p align="center"><img src="images/ogive.png" alt="Ogive" width="225"></p> | Ogive | 1 | Nose cone (spherical section); curved surface meeting a flat base plane at the perimeter |
| <p align="center"><img src="images/ellipsoid.png" alt="Ellipsoid" width="225"></p> | Ellipsoid | 1 | Non-uniform curvature with poles where mesh elements tend to collapse |
| <p align="center"><img src="images/paraboloid.png" alt="Paraboloid" width="225"></p> | Paraboloid | 1 | Curvature varying from tight at the vertex to nearly flat far from the axis |
| <p align="center"><img src="images/elliptic_cylinder.png" alt="Elliptic cylinder" width="225"></p> | Elliptic cylinder | 1 | Non-uniform curvature around the cross-section; tight curvature at minor-axis ends |
| <p align="center"><img src="images/cone.png" alt="Cone" width="225"></p> | Cone | 1 | Degenerate apex where surface converges to a point; element collapse at tip |
| <p align="center"><img src="images/annular_sector.png" alt="Annular sector" width="225"></p> | Annular sector | 1 | Wedge slice of a cylindrical shell; curved surfaces meeting angled cut planes |
| <p align="center"><img src="images/pipe.png" alt="Pipe" width="225"></p> | Pipe | 1 | Hollow cylindrical wall; thin annular cross-section with inner void |
| <p align="center"><img src="images/truncated_cone.png" alt="Truncated cone" width="225"></p> | Truncated cone | 1 | Linearly varying radius; mesh grading from wide base to narrow top |
| <p align="center"><img src="images/hemisphere.png" alt="Hemisphere" width="225"></p> | Hemisphere | 1 | Curved-to-flat transition at the cut plane; sharp edge where sphere meets plane |
| <p align="center"><img src="images/sphere.png" width="225"></p> | Sphere | 1 | Uniform curvature with poles; baseline for faceting error on curved surfaces |
| <p align="center"><img src="images/scaled_cylinder.png" alt="Scaled cylinder" width="225"></p> | Scaled cylinder | 1 | One shape emitted at any absolute size; separates genuine geometry failures from coupling to the mesher's absolute length settings |
| <p align="center"><img src="images/cylinder.png" width="225"></p> | Cylinder | 1 | Single curvature surface; baseline for cylindrical faceting accuracy |
| <p align="center"><img src="images/stepped_corner.png" alt="Stepped corner" width="225"></p> | Stepped corner | 1 | Cube with one octant removed (the Fichera corner); the smallest solid whose only non-convexity is one re-entrant vertex |
| <p align="center"><img src="images/cross_shaped.png" alt="Cross-shaped solid" width="225"></p> | Cross-shaped solid | 1 | Single non-convex body with four sharp 90-degree re-entrant corners |
| <p align="center"><img src="images/t_shaped.png" alt="T-shaped solid" width="225"></p> | T-shaped solid | 1 | Single non-convex body with two sharp 90-degree re-entrant corners |
| <p align="center"><img src="images/l_shaped.png" alt="L-shaped solid" width="225"></p> | L-shaped solid | 1 | Non-convex body with a sharp 90-degree re-entrant corner |
| <p align="center"><img src="images/wedge.png" alt="Wedge" width="225"></p> | Wedge | 1 | Acute dihedral angle (~17 degrees); tet quality degrades at sharp edges |
| <p align="center"><img src="images/pyramid.png" alt="Pyramid" width="225"></p> | Pyramid | 1 | Four flat faces converging to a degenerate apex point; element collapse at tip on planar faces |
| <p align="center"><img src="images/chamfered_box.png" alt="Chamfered box" width="225"></p> | Chamfered box | 1 | Angled planar chamfer faces at non-90-degree edge intersections |
| <p align="center"><img src="images/hexagonal_prism.png" alt="Hexagonal prism" width="225"></p> | Hexagonal prism | 1 | Non-90-degree planar edge angles; 120-degree junctions between flat faces |
| <p align="center"><img src="images/tetrahedral.png" width="225"></p> | Tetrahedron | 1 | Acute edges and vertices; mesh quality at sharp corners of a simplex |
| <p align="center"><img src="images/cuboid.png" width="225"></p> | Cuboid | 1 | All-planar baseline; tests basic flat-face meshing and 90-degree edges |

## Sweeping a parameter

Every model takes its dimensions as constructor arguments, so a study varies one and
leaves the rest alone rather than comparing two models that differ in several ways at
once:

```python
from model_benchmark_zoo import DihedralWedge

for angle in (20, 10, 5, 2, 1):
    model = DihedralWedge(angle=angle)
    model.export_h5m_file_with_cad_to_dagmc(
        filename=f"wedge_{angle}.h5m", material_tags=["1"],
        meshing_backend="gmsh", min_mesh_size=0.01, max_mesh_size=0.5,
    )
```

Two things are worth knowing before sweeping a size rather than an angle.

The meshing arguments that are lengths, `min_mesh_size`, `max_mesh_size` and
`tolerance`, are absolute distances, so they have to be scaled along with the model or
the sweep measures the settings instead of the geometry. `angular_tolerance` is an
angle and should be left alone. `ScaledCylinder` exists to isolate exactly this.

`analytic_volumes()` returns the exact volume of each solid, in the same order as the
material tags, for every model that has a closed form:

```python
from model_benchmark_zoo import Pipe

model = Pipe(height=20, outer_radius=5, inner_radius=4)
model.analytic_volumes()  # (565.4866776461628,)
```

Use it as the reference when checking how much volume a mesh loses. A facet chord lies
inside the surface it approximates, so a mesh comes out under the true volume for a
convex curved solid and exactly right for a planar one. OCCT's own volume cannot
measure that, because on a revolved or B-spline face it is an integral carrying an
error of its own.

## Installation

First clone the repository:

```bash
git clone https://github.com/fusion-energy/model_benchmark_zoo.git
cd model_benchmark_zoo
```

### Install using pip

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install .
```

This uses an [extra index](https://shimwell.github.io/wheels) for pre-built OpenMC wheels.

### Install using Mamba

Requires a Conda/Mamba distribution:

- [Miniforge](https://github.com/conda-forge/miniforge#miniforge-pypy3) (recommended as it includes mamba)
- [Anaconda](https://www.anaconda.com/download)
- [Miniconda](https://docs.conda.io/en/latest/miniconda.html)

```bash
mamba env create -f environment.yml
mamba activate model_benchmark_zoo
pip install .
```

If the environment solve fails, you can try [installing OpenMC from source](https://docs.openmc.org/en/stable/quickinstall.html) instead.

## Usage

Each model provides both a CSG definition and a CadQuery CAD assembly. Example scripts that compare CSG and DAGMC simulation results can be found in [the examples folder](https://github.com/fusion-energy/model_benchmark_zoo/tree/main/examples).
