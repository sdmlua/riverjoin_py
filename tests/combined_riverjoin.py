import riverjoin_py as rj
from pathlib import Path

# Defining the flowlines path for the testing
join_fl = Path(
    # "/Users/Supath/Downloads/SDML/RiverJoin/testdata/streams_715.gpkg"
    "/Users/Supath/Downloads/SDML/FIMin3Steps/output/flood_03020202/03020202/nwm_subset_streams.gpkg"
)  # Path to join flowlines
target_fl = Path(
    "/Users/Supath/Downloads/SDML/RiverJoin/testdata/SWORDv16_flowlines.gpkg"
)  # Path to target flowlines
join_fl_layer = "nwm_subset_streams"  # "streams_715"  # Layer name of the join_fl (if GPKG or GDB)
target_fl_layer = (
    "global_sword_reaches_v16_OID32"  # Layer name of the target_fl (if GPKG or GDB)
)
boundary = Path(
    "/Users/Supath/Downloads/SDML/RiverJoin/testdata/test_boundary.shp"
)  # Path to an explicit boundary polygon for clipping else it uses the bbox of the join flowlines
boundary_layer = None  # Layer name inside boundary (if GPKG or GDB) if SHP or kml or json, this can be None
output_clip_layer = None  # Layer name for the clipped geopackage, if not provided it defaults to "ClippedFlowlines"


# Combined test function to run the entire riverjoin workflow
def test_combined_riverjoin():
    rj.run_riverjoin(
        join_fl=join_fl,
        target_fl=target_fl,
        unique_id="LINKNO",   #FIM = HydroID
        unique_id_nextDown="DSLINKNO", # NextDownID
        target_reach_unique_id_field="reach_id",
        join_fl_layer=join_fl_layer,
        target_fl_layer=target_fl_layer,
        boundary=None,
        boundary_layer=None,
        output_clip_layer=None,
        node_output_layer=None,
        strm_order_field="strmOrder",
        filter_eqn=None,
        spacing_join_fl=500,  # Spacing between noded points on join flowlines-->required in initial steps
        node_spacing=400,  # specify spacing in meters; to get attribute to the extracted flowlines
        node_number = None #if spacing is there, node_number should be None
    )
    print("Combined riverjoin workflow test completed successfully.")
