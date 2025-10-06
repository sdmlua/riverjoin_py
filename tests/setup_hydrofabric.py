import riverjoin_py as rj
from pathlib import Path

# Defining the flowlines path for the testing
join_fl = Path(
    "/Users/supath/Downloads/MSResearch/RiverJoin/testdata/streams_715.gpkg"
)  # Path to join flowlines
target_fl = Path(
    "/Users/supath/Downloads/MSResearch/RiverJoin/testdata/SWORDv16_flowlines.gpkg"
)  # Path to target flowlines
join_fl_layer = "streams_715"  # Layer name of the join_fl (if GPKG or GDB)
target_fl_layer = (
    "global_sword_reaches_v16_OID32"  # Layer name of the target_fl (if GPKG or GDB)
)
boundary = Path(
    "/Users/supath/Downloads/MSResearch/RiverJoin/testdata/test_boundary.shp"
)  # Path to an explicit boundary polygon for clipping else it uses the bbox of the join flowlines
boundary_layer = None  # Layer name inside boundary (if GPKG or GDB) if SHP or kml or json, this can be None
output_clip_layer = None  # Layer name for the clipped geopackage, if not provided it defaults to "ClippedFlowlines"


# Test the clipping functionality with join_fl, target_fl as geopackage file and without the boundary
def test_clipping():
    rj.clip_flowlines(
        join_fl=join_fl,
        target_fl=target_fl,
        join_fl_layer=join_fl_layer,
        target_fl_layer=target_fl_layer,
        # boundary=boundary,  #If user have a specific boundary polygon to clip, provide the path here else it will use the bbox of the join flowlines
        # boundary_layer=boundary_layer, #If the boundary file is in geopackage or file geodatabase, provide the layer name, None is for shapefile or other boundary format
        # output_clip_layer=output_clip_layer,    #If user want to provide a specific layer name for the clipped geopackage, provide the name here else it will default to "ClippedFlowlines"
    )
    print("Clipping test completed successfully.")
