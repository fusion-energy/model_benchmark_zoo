from model_benchmark_zoo import PinholeDuct
from model_benchmark_zoo.comparison import assert_tally_agreement, read_tally
import openmc
import pytest

# Gmsh needs Mesh.MeshSizeFromCurvature to put enough triangles round the duct, and
# cad_to_dagmc has no argument for it. The README and the model's docstring say so.
# This test is strict, so it fails, and all three want changing, once Gmsh passes.
kwargs_options = [pytest.param({'meshing_backend': 'gmsh',
        'min_mesh_size': 0.001,
        'max_mesh_size': 5}, marks=pytest.mark.xfail(strict=True, raises=Exception,
        reason='the Gmsh backend of cad_to_dagmc does not refine the duct')),
        {'meshing_backend': 'cad-to-dagmc-mesher',
        'tolerance': 0.01,
        'angular_tolerance': 0.2,},]

@pytest.mark.parametrize('kwargs', kwargs_options)
def test_compare(kwargs):
    # materials used in both simulations
    mat1 = openmc.Material(name='1')
    mat1.add_nuclide('Fe56', 1)
    mat1.set_density('g/cm3', 7.9)
    mat2 = openmc.Material(name='2')
    mat2.add_nuclide('Be9', 1)
    mat2.set_density('g/cm3', 1)

    # geometry used in both simulations
    common_geometry_object = PinholeDuct(shield_width=50, shield_thickness=50, duct_diameter=0.01, detector_width=10, detector_thickness=2)
    # just writing a CAD step file for visulisation
    common_geometry_object.export_stp_file("pinhole_duct.stp")

    mat1_filter = openmc.MaterialFilter(mat1)
    tally1 = openmc.Tally(name='mat1_flux_tally')
    tally1.filters = [mat1_filter]
    tally1.scores = ['flux']

    mat2_filter = openmc.MaterialFilter(mat2)
    tally2 = openmc.Tally(name='mat2_flux_tally')
    tally2.filters = [mat2_filter]
    tally2.scores = ['flux']

    my_tallies = openmc.Tallies([tally1, tally2])

    my_settings = openmc.Settings()
    my_settings.batches = 10
    my_settings.inactive = 0
    my_settings.particles = 500
    my_settings.run_mode = 'fixed source'

    # Create a DT beam aimed down the duct, a little off its axis
    my_source = openmc.IndependentSource()
    my_source.space = openmc.stats.Point((0.0005, 0.0003, -0.5))
    my_source.angle = openmc.stats.Monodirectional((0, 0, 1))
    my_source.energy = openmc.stats.Discrete([14e6], [1])
    my_settings.source = my_source

    # making openmc.Model with CSG geometry
    csg_model = common_geometry_object.csg_model(materials=[mat1, mat2])
    csg_model.tallies = my_tallies
    csg_model.settings = my_settings

    output_file_from_csg = csg_model.run()

    # extracting the tally result from the CSG simulation
    with openmc.StatePoint(output_file_from_csg) as sp_from_csg:
        csg_result1 = read_tally(sp_from_csg, "mat1_flux_tally")
        csg_result2 = read_tally(sp_from_csg, "mat2_flux_tally")

    # making openmc.Model with DAGMC geometry
    common_geometry_object.export_h5m_file_with_cad_to_dagmc(
        filename='pinhole_duct.h5m',
        material_tags=['1', '2'],
        **kwargs
    )
    dag_model = common_geometry_object.dagmc_model(
        h5m_filename='pinhole_duct.h5m',
        materials=[mat1, mat2]
    )
    dag_model.tallies = my_tallies
    dag_model.settings = my_settings

    output_file_from_cad = dag_model.run()

    # extracting the tally result from the DAGMC simulation
    with openmc.StatePoint(output_file_from_cad) as sp_from_cad:
        cad_result1 = read_tally(sp_from_cad, "mat1_flux_tally")
        cad_result2 = read_tally(sp_from_cad, "mat2_flux_tally")

    assert_tally_agreement(cad_result1, csg_result1)
    assert_tally_agreement(cad_result2, csg_result2)
