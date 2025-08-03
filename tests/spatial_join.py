import riverjoin_py as rj
from pathlib import Path

# Defining the flowlines path for the testing
join_fl = Path(
    "/Users/supath/Downloads/MSResearch/RiverJoin/testdata/streams_715.gpkg"
)  # Path to join flowlines

join_fl_layer = "streams_715"  # Layer name of the join_fl (if GPKG or GDB)

boundary = Path('/Users/supath/Downloads/MSResearch/RiverJoin/testdata/test_boundary.shp')  # Path to an explicit boundary polygon for clipping else it uses the bbox of the join flowlines
boundary_layer = None  # Layer name inside boundary (if GPKG or GDB) if SHP or kml or json, this can be None
output_clip_layer = None  # Layer name for the clipped geopackage, if not provided it defaults to "ClippedFlowlines"

# #Step 1 - get the intersected flowlines using buffer of target flowlines
# def test_buffer_intersection():
#     rj.StreamNetworkExtractor(
#         join_fl=join_fl,
#         unique_id="LINKNO",
#         buffer_distance=100,
#         join_fl_layer=join_fl_layer,
#     )
#     print("Buffer intersection test completed successfully.")
    
#Step 2 - Traced the downstream disconnected segments 
def test_traced_downstream():
    rj.traced_downstream(
        unique_id = "LINKNO",
        unique_id_nextDown = "DSLINKNO",    # NextDownID column name in the join flowlines
        join_fl = join_fl,
        join_fl_layer = join_fl_layer
    )
    print("Traced downstream test completed successfully.")

#Step 3- Check the situation whether it needs further extraction or not
def situation_check():
    rj.check_situation(
    )
    print(f"Situation check completed with result")