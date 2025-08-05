from numpy import spacing
import riverjoin_py as rj
from pathlib import Path

# Defining the flowlines path for the testing
join_fl = Path(
    "/Users/supath/Downloads/MSResearch/RiverJoin/testdata/streams_715.gpkg"
)  # Path to join flowlines

join_fl_layer = "streams_715"  # Layer name of the join_fl (if GPKG or GDB)

target_fl = Path(
    "/Users/supath/Downloads/MSResearch/RiverJoin/testdata/SWORDv16_flowlines.gpkg"
)  # Path to target flowlines
target_fl_layer = (
    "global_sword_reaches_v16_OID32"  # Layer name of the target_fl (if GPKG or GDB)
)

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
    
# #Step 2 - Traced the downstream disconnected segments 
# def test_traced_downstream():
#     rj.traced_downstream(
#         unique_id = "LINKNO",
#         unique_id_nextDown = "DSLINKNO",    # NextDownID column name in the join flowlines
#         join_fl = join_fl,
#         join_fl_layer = join_fl_layer
#     )
#     print("Traced downstream test completed successfully.")

# #Step 3- Check the situation whether it needs further extraction or not
# def test_situation_check():
#     rj.check_situation(
#     )
#     print(f"Situation check completed with result")
    
# #Step 4: 4.1 - Create nodes for the perpendicular lines
# def test_create_perpendicular_nodes():
#     rj.create_nodes(
#     target_reach_unique_id_field = 'reachid',
#     spacing = 200, #default is 200m, can be adjusted as needed
#     )   
#     print("Perpendicular nodes created successfully.")
    
# #Step 4: 4.2 - Generate perpendicular lines along the nodes
# def test_generate_perpendicular_lines():
#     rj.generate_perpendicular_lines(
#         spacing=200,  # Same spacing as used in create_nodes
#         perp_line_length=600,  # can be changed as per requirement
#     )
#     print("Perpendicular lines generated successfully.")
    

# #Step 4: 4.3 - Clean the perpendicular lines which intersect with the flowlines that are already extracted in the previous steps
# def test_clean_perpendicular_lines():
#     rj.PerpendicularCleaner(
#         spacing=200,  # Same spacing as used in create_nodes
#         perp_line_length=600,  # Same length as used in generate_perpendicular_lines
#     )
#     print("Perpendicular lines cleaned successfully.")
    
# #Step 4: 4.4  - Perform the spatial join between the original flowlines and the remaining perpendicular lines
# def test_spatial_join_with_perpendicular_lines():
#     rj.SpatialJoinWithPerpendicularlines(
#         join_fl = join_fl,
#         join_fl_layer = join_fl_layer,
#         unique_id = "LINKNO",
#         min_join_count = 5, # Minimum number of perpendicular lines to consider a flowline valid, can be adjusted based on the dataset
#         min_strm_order = 2,  # Minimum stream order to consider a flowline valid, can be adjusted based on the dataset
#     )
    
# #Step 4: 4.5 - Merge the already extracted flowlines with the perpendicular based extracted flowlines
# def test_merge_and_drop_duplicates():
#     rj.merge_and_drop_duplicates(
#         join_fl=join_fl,
#         join_fl_layer=join_fl_layer
#     )
#     print("Merged and deduplicated flowlines successfully.")

#Step 4: 4.6 - Reconstruct the disconnected segments, which gives the final output of the flowline network
def test_reconstruct_disconnected_segments():
    rj.ReconstructDisconnectedSegments(
        unique_id = "LINKNO",
        unique_id_nextDown = "DSLINKNO",
        join_fl = join_fl
    )
    print("Reconstructed disconnected segments successfully.")
    

#Vizualization of the flowlines
def test_vizualization():
    rj.VizualizeOutputInteractively(
        join_fl = join_fl,
        target_fl = target_fl,
        target_reach_unique_id_field = 'reach_id',
        unique_id = 'LINKNO',
        join_fl_layer = join_fl_layer,
        target_fl_layer = target_fl_layer
    )