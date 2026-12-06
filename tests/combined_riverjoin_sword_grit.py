# Test on GRIT and SWORD flowlines-->BIFURCATION TESTING
import riverjoin as rj
from pathlib import Path

vpu_id = "AS"  # VPU ID for the testing

# Defining the flowlines path for the testing
join_fl = Path(
    # f"../GRIT/GRITv1.0_reaches_{vpu_id}_EPSG4326.gpkg"
    "/Users/Supath/Downloads/SDML/RiverJoin/testdata/GRITv1.0_reaches_AS_EPSG4326.gpkg"
)  # Path to join flowlines

target_fl = Path(
    # "../SWORD/SWORD_v17b_gpkg/as_sword_reaches_v17b.gpkg"
    "/Users/Supath/Downloads/SDML/RiverJoin/MERIT_SWORD/global_sword_reaches_v17b.gpkg"
)  # Path to target flowlines

join_fl_layer = "lines_clip_PfafBasin44"  # Layer name of the join_fl (if GPKG or GDB)
target_fl_layer = "global_sword_reaches_v17b"  # Layer name of the target_fl (if GPKG or GDB)

boundary = Path(
    "./testdata/test_boundary.shp"
)  # Path to an explicit boundary polygon for clipping else it uses the bbox of the join flowlines
boundary_layer = None  # Layer name inside boundary (if GPKG or GDB) if SHP or kml or json, this can be None
output_clip_layer = None  # Layer name for the clipped geopackage, if not provided it defaults to "ClippedFlowlines"
identifier_base = f"grit_{vpu_id}_sword_buffer150_perplg1000"  # It is optional=None; it is just for clarity in the output layer names for GPKG, and more important if user wants to investigate multiple runs with different parameters. The scenario-specific suffix is appended below.

# Field names
unique_id = "global_id"
unique_id_nextDown = "downstream_line_ids"
target_reach_unique_id_field = "reach_id"

# ---------------------------------------------------------------------------
# Two run scenarios — toggle the three settings (target field, width field,
# and keep_extracted_siblings) as a group:
#
#   Scenario 1 — keep ALL siblings, no width filtering:
#       target_nextdown_field     = None                 (irrelevant when keep=True)
#       join_fl_reach_width_field = None                 (width pruning OFF)
#       keep_extracted_siblings   = True                 (skip rule bypassed)
#
#   Scenario 2 — match target flowlines, width-aware:
#       target_nextdown_field     = "rch_id_dn"          (valid -> detect bifurcation)
#       join_fl_reach_width_field = "grwl_width_median"  (valid -> width pruning ON)
#       keep_extracted_siblings   = False                (apply target-based skip rule)
# ---------------------------------------------------------------------------

# --- Scenario 1 (uncomment this block if commenting out Scenario 2 below) ---
# target_nextdown_field     = None # "rch_id_dn"
# join_fl_reach_width_field = None # "grwl_width_median"
# keep_extracted_siblings   = True
# identifier                = f"{identifier_base}_no_tgt_nxtdn_width_field"

# --- Scenario 2 (uncomment this block if commenting out Scenario 1 above) ---
target_nextdown_field     = "rch_id_dn"
join_fl_reach_width_field = "grwl_width_median"
keep_extracted_siblings   = False
identifier                = f"{identifier_base}_with_tgt_nxtdn_width_field"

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
        min_join_count=3,  # I added
        # strm_order_field="order_",
        # min_strm_order=2,
        # Parameters to prune downstream reaches by width distribution during downstream tracing for bifurcated flowlines.
        # transfer_attributes=False,
        # node_spacing=400,  # specify spacing in meters; to get attribute to the extracted flowlines
        # node_number = 10 # if spacing is there, node_number should be None
        # run_bifurcation_pass=False,  # Whether to run the bifurcation pass for downstream tracing; it is optional and defaults to True.
        target_nextdown_field=target_nextdown_field,
        join_fl_reach_width_field=join_fl_reach_width_field,  # can be None if you don't want to use width-based pruning, or if this field is not available in the dataset.
        # Using a reach-width field is recommended. If unavailable, you can use a substitute field,
        # which can represent reaches size (at bifurcations), such as DSContArea in GEOGLOWS (total upstream drainage area)
        # or uparea in MERIT-Basins (upstream drainage basin area in km2).
        # # Bifurcations are detected automatically; set transfer_attributes=True (by default) to use transferred attributes in the tracing.
        # width_preview_hops=3, # how many hops downstream to preview the width distribution for setting the width_ratio_threshold
        width_ratio_threshold=0.8, # Prunes children reaches whose average width is < ratio × largest (default ratio 0.5). Only effective in Scenario 2 (width field set).
        keep_extracted_siblings=keep_extracted_siblings, # True (Scenario 1): keep every unextracted sibling; False (Scenario 2): apply target-based skip rule.
    )
    print("\nCombined riverjoin workflow test completed successfully.")
