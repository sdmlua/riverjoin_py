## How to run in Terminal: 
    # show print()s: pytest -s tests/combined_riverjoin_Loop_Sample.py
    # hide print()s: pytest tests/combined_riverjoin_Loop_Sample.py

## Test on SWORD and FIM HF flowlines in Loop, as an example

import riverjoin as rj
from pathlib import Path

import re
import time

BASE_HAND = Path("/Volumes/MacOS/UA/Dataset/hand_fim_4_8_6_1")

huc_pat = re.compile(r"^\d{8}$")
huc_ids = sorted(
    p.name for p in BASE_HAND.iterdir()
    if p.is_dir() and huc_pat.match(p.name)
)

# print(f"Found {len(huc_ids)} HUC folders")
# print(huc_ids[:10] )  # preview first 10

total = len(huc_ids)

target_fl = Path("/Volumes/MacOS/UA/Dataset/SWORD/SWORD_v17b_gpkg/na_sword_reaches_v17b.gpkg")  # Path to target flowlines
target_fl_layer = ("reaches")  # Layer name of the target_fl (if GPKG or GDB)

# --- break settings (seconds) ---
RUN_INTERVAL = 60 * 60       # 1 hour
BREAK_DURATION = 5 * 60     # 5 minutes

def run_loop():
    start_cycle = time.time()  # time since last break

    for i, huc_id in enumerate(huc_ids, 1):
        # Check if we've been running for >= 1 hour since last break
        elapsed = time.time() - start_cycle
        if elapsed >= RUN_INTERVAL:
            print(
                f"\nReached {RUN_INTERVAL/60:.0f} minutes of runtime; "
                f"sleeping for {BREAK_DURATION/60:.0f} minutes..."
            )
            time.sleep(BREAK_DURATION)
            start_cycle = time.time()  # reset timer after the break

        print(f"\n[{i}/{total}] Processing HUC {huc_id} ...")

        # Defining the flowlines path for the testing
        join_fl = BASE_HAND / huc_id / "branches" / "0" / "demDerived_reaches_split_filtered_addedAttributes_crosswalked_0.gpkg"  # Path to join flowlines
        join_fl_layer = "demDerived_reaches_split_filtered_addedAttributes_crosswalked_0"  # Layer name of the join_fl (if GPKG or GDB)
        
        # boundary = Path(
        #     "./testdata/test_boundary.shp"
        # )  # Path to an explicit boundary polygon for clipping else it uses the bbox of the join flowlines
        # boundary_layer = None  # Layer name inside boundary (if GPKG or GDB) if SHP or kml or json, this can be None
        # output_clip_layer = None  # Layer name for the clipped geopackage, if not provided it defaults to "ClippedFlowlines"
        identifier = huc_id  # It is optional=None; it is just for clarity in the output layer names for GPKG, and more important if user wants to investigate multiple runs with different parameters

        # Combined test function to run the entire riverjoin workflow
        rj.run_riverjoin(
            join_fl=join_fl,
            target_fl=target_fl,
            unique_id="HydroID",  # FIM = HydroID
            unique_id_nextDown="NextDownID",  # NextDownID
            target_reach_unique_id_field="reach_id",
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
                "(Join_Count >= 2 & order_ > 2) OR Join_Count >= 5",
            ],  # "COLUMNS" to print the column names

            # Option 2: Lower priority
            # min_join_count=5,   # I added
            # strm_order_field="order_",
            # min_strm_order=2,

            # transfer_attributes=False,
            # node_spacing=400,  # specify spacing in meters; to get attribute to the extracted flowlines
            # node_number = 10 # if spacing is there, node_number should be None

            # Bifurcations are detected automatically; set transfer_attributes=True (by default) to use transferred attributes in the tracing.
            # run_bifurcation_pass      = False,  # Whether to run the bifurcation pass for downstream tracing; it is optional and defaults to True.
            target_nextdown_field       = "reach_id_dn",
            # join_fl_reach_width_field = None, # can be None if you don't want to use width-based pruning, or if this field is not available in the dataset.
                                                # Using a reach-width field is recommended. If unavailable, you can use a substitute field,
                                                # which can represent reaches size (at bifurcations), such as DSContArea in GEOGLOWS (total upstream drainage area)
                                                # or uparea in MERIT-Basins (upstream drainage basin area in km2).

            # # Parameters to prune downstream reaches by width distribution during downstream tracing for bifurcated flowlines.
            # width_preview_hops=3, # how many hops downstream to preview the width distribution for setting the width_ratio_threshold
            width_ratio_threshold=0.8, # Prunes children reaches whose average width is < ratio × largest (default ratio 0.5)
        )
        print("\nCombined riverjoin workflow test completed successfully.")

def test_combined_riverjoin():
    # this is what pytest will run
    run_loop()

if __name__ == "__main__":
    run_loop()