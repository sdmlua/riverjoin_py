## How to run in Terminal: 
    # show print()s: pytest -s tests/combined_riverjoin_nonLoop_Case5_Sample_SWORD_GRIT.py
    # hide print()s: pytest tests/combined_riverjoin_nonLoop_Case5_Sample_SWORD_GRIT.py

## Test on FIM HF and SWORD flowlines

import riverjoin as rj
from pathlib import Path

vpu_id = "AF"  # VPU ID for the testing

# Defining the flowlines path for the testing
join_fl = Path(
    f"/Volumes/MacOS/UA/Dataset/GRIT/GRITv1.0_reaches_{vpu_id}_EPSG4326.gpkg"
)  # Path to join flowlines
target_fl = Path(
    "/Volumes/MacOS/UA/Dataset/SWORD/SWORD_v17b_gpkg/as_sword_reaches_v17b.gpkg"
)  # Path to target flowlines
join_fl_layer = "lines"  # Layer name of the join_fl (if GPKG or GDB)
target_fl_layer = (
    "reaches"  # Layer name of the target_fl (if GPKG or GDB)
)

boundary = Path(
    "./testdata/test_boundary.shp"
)  # Path to an explicit boundary polygon for clipping else it uses the bbox of the join flowlines
boundary_layer = None  # Layer name inside boundary (if GPKG or GDB) if SHP or kml or json, this can be None
output_clip_layer = None  # Layer name for the clipped geopackage, if not provided it defaults to "ClippedFlowlines"
identifier = f"grit_{vpu_id}_sword_buffer150_perplg1000_ratio08"  # It is optional=None; it is just for clarity in the output layer names for GPKG, and more important if user wants to investigate multiple runs with different parameters

# Field names
unique_id                 = "global_id"
unique_id_nextDown        = "downstream_line_ids"
target_reach_unique_id_field = "reach_id"
target_nextdown_field     = "reach_id_dn"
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

        buffer_distance=150,
        # spacing_join_fl=200,   # Spacing between noded points on join flowlines to generate perp lines-->required in initial steps
        perp_line_length=1000,  # Length of the perpendicular lines

        # # Option 1: Higher priority
        # # filter_eqn=None,   # Use the default logic
        # filter_eqn=[
        #     "COLUMNS",
        #     "(Join_Count >= 2 & order_ >= 2) OR Join_Count >= 5",
        # ],  # "COLUMNS" to print the column names

        # Option 2: Lower priority
        min_join_count=3,   # I added
        # strm_order_field="order_",
        # min_strm_order=2,

        # Parameters to prune downstream reaches by width distribution during downstream tracing for bifurcated flowlines.
        # transfer_attributes=False,
        # node_spacing=400,  # specify spacing in meters; to get attribute to the extracted flowlines
        # node_number = 10 # if spacing is there, node_number should be None

        # run_bifurcation_pass=False,  # Whether to run the bifurcation pass for downstream tracing; it is optional and defaults to True.
        target_nextdown_field=target_nextdown_field,
        join_fl_reach_width_field=join_fl_reach_width_field, # can be None if you don't want to use width-based pruning, or if this field is not available in the dataset.
                                                             # Using a reach-width field is recommended. If unavailable, you can use a substitute field,
                                                             # which can represent reaches size (at bifurcations), such as DSContArea in GEOGLOWS (total upstream drainage area)
                                                             # or uparea in MERIT-Basins (upstream drainage basin area in km2).

        # # Bifurcations are detected automatically; set transfer_attributes=True (by default) to use transferred attributes in the tracing.
        # width_preview_hops=3, # how many hops downstream to preview the width distribution for setting the width_ratio_threshold
        width_ratio_threshold=0.8, # Prunes children reaches whose average width is < ratio × largest (default ratio 0.5)
    )
    print("\nCombined riverjoin workflow test completed successfully.")