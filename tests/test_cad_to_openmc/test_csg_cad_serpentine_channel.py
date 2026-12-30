from model_benchmark_zoo import SerpentineChannel
from model_benchmark_zoo.comparison import assert_tally_agreement, read_tally
import openmc
import pytest

# CAD_to_OpenMC lists a triangle file for one of the channel's shared faces that
# it never writes, and stops when it comes to load it. Strict, so this turns
# into a failure to remove once CAD_to_OpenMC handles it.
@pytest.mark.xfail(
    strict=True,
    raises=OSError,
    reason="CAD_to_OpenMC does not write the triangles of one shared face",
)
def test_compare():
    # materials used in both simulations
    mat1 = openmc.Material(name='1')
    mat1.add_nuclide('Fe56', 1)
    mat1.set_density('g/cm3', 1)
    mat2 = openmc.Material(name='2')
    mat2.add_nuclide('Be9', 1)
    mat2.set_density('g/cm3', 1)

    # geometry used in both simulations
    common_geometry_object = SerpentineChannel(length=20, thickness=3, pitch=3, channel_radius=0.5, straight=14, legs=4)
    # just writing a CAD step file for visulisation
    common_geometry_object.export_stp_file("serpentine_channel.stp")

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

    # Create a DT point source in the block, between the two middle legs
    my_source = openmc.IndependentSource()
    my_source.space = openmc.stats.Point((0, 0, 0))
    my_source.angle = openmc.stats.Isotropic()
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
    common_geometry_object.export_h5m_file_with_cad_to_openmc(
        h5m_filename='serpentine_channel.h5m',
        material_tags=['1', '2'],
    )
    dag_model = common_geometry_object.dagmc_model(
        h5m_filename='serpentine_channel.h5m',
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
