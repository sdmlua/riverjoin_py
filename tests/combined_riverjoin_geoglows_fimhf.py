## How to run in Terminal: 
    # show print()s: pytest -s tests/combined_riverjoin_geoglows_fimhf.py
    # hide print()s: pytest tests/combined_riverjoin_geoglows_fimhf.py

# Test on FIM HF and GEOGLOWS flowlines

import riverjoin as rj
from pathlib import Path

huc_id = "03020202"  # HUC ID for the testing
vpu_id = "712"  # VPU ID for the testing

# Defining the flowlines path for the testing
join_fl = Path(
    f"../hand_fim_4_8_6_1/{huc_id}/branches/0/demDerived_reaches_split_filtered_addedAttributes_crosswalked_0.gpkg"
)  # Path to join flowlines
join_fl_layer = "demDerived_reaches_split_filtered_addedAttributes_crosswalked_0"  # Layer name of the join_fl (if GPKG or GDB)

# target_fl = Path("../GEOGLOWS/geoglows-v2/hydrography/MergedOne_WBDHU8/streams_WBDHU8.gpkg")  # Path to target flowlines
# target_fl_layer = "streams_WBDHU8"  # Layer name of the target_fl (if GPKG or GDB)

target_fl = Path(
    f"../GEOGLOWS/geoglows-v2/hydrography/vpu={vpu_id}/streams_{vpu_id}.gpkg"
)  # Path to target flowlines
target_fl_layer = f"streams_{vpu_id}"  # Layer name of the target_fl (if GPKG or GDB)

boundary = Path(
    "./testdata/test_boundary.shp"
)  # Path to an explicit boundary polygon for clipping else it uses the bbox of the join flowlines
boundary_layer = None  # Layer name inside boundary (if GPKG or GDB) if SHP or kml or json, this can be None
output_clip_layer = None  # Layer name for the clipped geopackage, if not provided it defaults to "ClippedFlowlines"
# identifier = "GEOG_FIM_13080002"  # It is optional=None; it is just for clarity in the output layer names for GPKG, and more important if user wants to investigate multiple runs with different parameters
identifier = f"fim_hf_{huc_id}_geogl_{vpu_id}_bu80_per700_JC2_od2"

# Field names
unique_id                 = "HydroID"
unique_id_nextDown        = "NextDownID"
target_reach_unique_id_field = "LINKNO"
target_nextdown_field     = "DSLINKNO"
join_fl_reach_width_field = None # "grwl_width_median"

# Combined test function to run the entire riverjoin workflow
def test_combined_riverjoin():
    rj.run_riverjoin(
        join_fl=join_fl,
        target_fl=target_fl,
        unique_id=unique_id,  # FIM = HydroID
        unique_id_nextDown=unique_id_nextDown,  # NextDownID
        target_reach_unique_id_field=target_reach_unique_id_field,
        join_fl_layer=join_fl_layer,
        target_fl_layer=target_fl_layer,
        boundary=None,
        
        boundary_layer=None,
        output_clip_layer=None,
        node_output_layer=None,
        identifier=identifier,
        
        buffer_distance=80,
        # spacing_join_fl=200,   # Spacing between noded points on join flowlines to generate perp lines-->required in initial steps
        perp_line_length=700,  # Length of the perpendicular lines
        
        # Option 1: Higher priority
        # filter_eqn=None,   # Use the default logic
        filter_eqn=[
            "COLUMNS",
            "(Join_Count >= 2 & order_ >= 2) OR Join_Count >= 5",
        ],  # "COLUMNS" to print the column names
        
        # Option 2: Lower priority
        # min_join_count=5,   # I added
        # strm_order_field="order_",
        # min_strm_order=2,
        
        # transfer_attributes=False,
        # node_spacing=400,  # specify spacing in meters; to get attribute to the extracted flowlines
        # node_number = 10 # if spacing is there, node_number should be None

        # # No bifurcation for GEOGLOWS flowlines, if there are any, the following parameters should be set
        # target_nextdown_field=target_nextdown_field,
        # join_fl_reach_width_field=join_fl_reach_width_field
    )
    print("Combined riverjoin workflow test completed successfully.")