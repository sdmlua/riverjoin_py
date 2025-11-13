import riverjoin_py as rj
from pathlib import Path

# Defining the flowlines path for the testing
join_fl = Path(
    "/Users/Supath/Downloads/SDML/RiverJoin/testdata/streams_715.gpkg"
)  # Path to join flowlines
target_fl = Path(
    "/Users/Supath/Downloads/SDML/RiverJoin/testdata/SWORDv16_flowlines.gpkg"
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


# Step 1 - get the intersected flowlines using buffer of target flowlines
def test_buffer_intersection():
    rj.StreamNetworkExtractor(
        join_fl=join_fl,
        unique_id="LINKNO",
        buffer_distance=100,
        join_fl_layer=join_fl_layer,  # It is optional if the join_fl is not GPKG or GDB
        # output_clip_layer=output_clip_layer, #It is optional, optional to every other upcoming steps including this if user already doesnot provide any values for clipping step
        # identifier = "test", #It is optional=None, it is just for clarity in the output layer names for GPKG, and more important if user wants to investigate multiple runs with different parameters
    )
    print("Buffer intersection test completed successfully.")


# Step 2 - Traced the downstream disconnected segments
def test_traced_downstream():
    rj.traced_downstream(
        unique_id="LINKNO",
        unique_id_nextDown="DSLINKNO",  # NextDownID column name in the join flowlines
        join_fl=join_fl,
        join_fl_layer=join_fl_layer,
        # identifier = "test" #It is optional=None, it is same as above if user wants to traced downstream for the same extracted flowline layer. This name helps to grab the right layer, if nothing is passes, grabs the default one
    )
    print("Traced downstream test completed successfully.")


# Step 3- Check the situation whether it needs further extraction or not
def test_situation_check():
    rj.check_situation()
    print(f"Situation check completed with result")


# Step 4: 4.1 - Create nodes for the perpendicular lines
def test_create_perpendicular_nodes():
    rj.create_nodes(
        target_reach_unique_id_field="reach_id",
        # output_clip_layer=output_clip_layer #optional, if not provided it defaults to "ClippedFlowlines"
        # identifier = "test", #It is optional=None, it is just for unique identification of different output layer name or generation of output_layer name
        # node_output_layer = None, #It is optional=None, if not provided it defaults to automated generated name of - f"nodes_space_{spacing_tag}m{suffix}"
        spacing=200,  # default is 200m, can be adjusted as needed
    )
    print("Perpendicular nodes created successfully.")


# Step 4: 4.2 - Generate perpendicular lines along the nodes
def test_generate_perpendicular_lines():
    rj.generate_perpendicular_lines(
        spacing=200,  # Same spacing as used in create_nodes
        perp_line_length=600,  # can be changed as per requirement
        # identifier = "test", #It is optional=None, it is just for grabbing the right node layer
        # node_output_layer = None, #It is optional=None, Same as above
    )
    print("Perpendicular lines generated successfully.")


# Step 4: 4.3 - Clean the perpendicular lines which intersect with the flowlines that are already extracted in the previous steps
def test_clean_perpendicular_lines():
    rj.PerpendicularCleaner(
        spacing=200,  # Same spacing as used in create_nodes
        perp_line_length=600,  # Same length as used in generate_perpendicular_lines
        # identifier = "test", #It is optional=None, by default it makes the layer name else grab traced layer from "join_fl_traced_extracted_reaches_{identifier}" and  creates a output of f"perp_lines_notcross_{identifier}"
    )
    print("Perpendicular lines cleaned successfully.")


# #View the fields of the flowline dataset to decide how you want to set the parameters for the next steps
# def test_view_flowline_fields():
#     rj.FlowlineFieldViewer(
#         boundary_path=join_fl,
#         layer_name=join_fl_layer,  # Optional if the join_fl is not GPKG or GDB
#         # show_types=True,  # If True, print column names with data types
#         limit=5,  # Number of sample rows to preview
#     )

# Step 4: 4.4  - Perform the spatial join between the original flowlines and the remaining perpendicular lines
"""
User can have their own expression based on the requirement and the fields available in their flowline dataset.
Note: All the executions are based on precedence rules of python pandas eval/query method.
For example, 

Minimum join count only
"Join_Count >= 5"

Using the alias --> auto-mapped:
"min_join_count >= 5" will becomes "Join_Count >= 5"

Combine conditions
"(Join_Count >= 6) & (stream_order > 2)"/ "(Join_Count >= 6) AND (stream_order > 2)"
"(Join_Count >= 6) | (stream_order > 2)"/ "(Join_Count >= 6) OR (stream_order > 2)"

OR logic
"(Join_Count >= 8) OR (stream_order >= 4)" ⟶ normalized to ... | ...

Arithmetic on columns
"(width_m / area_km2) < 0.5 & Join_Count >= 5"

User can send any numbers of expressions as a list, which will be combined with AND logic 
filter_eqn =
            [
                "Join_Count >= 5 OR stream_order > 2",      #expr1
                "slope < 0.001",                #expr2
                "width_m < 300"                 #expr3
            ]
    This will be executed as mask = expr1 & expr2 & expr3

Or without list, User can also send like this:
Join_Count >= 5 OR stream_order > 2 AND slope < 0.001
"""


def test_spatial_join_with_perpendicular_lines():
    rj.SpatialJoinWithPerpendicularlines(
        join_fl=join_fl,
        join_fl_layer=join_fl_layer,  # Optional if the join_fl is not GPKG or GDB
        unique_id="LINKNO",
        min_join_count=5,  # Minimum number of perpendicular lines to consider a flowline valid, can be adjusted based on the dataset
        min_strm_order=2,  # Minimum stream order to consider a flowline valid, can be adjusted based on the dataset
        strm_order_field="strmOrder",  # Stream order field name in the join flowlines
    )


# Step 4: 4.5 - Merge the already extracted flowlines with the perpendicular based extracted flowlines
def test_merge_and_drop_duplicates():
    rj.merge_and_drop_duplicates(join_fl=join_fl, join_fl_layer=join_fl_layer)
    print("Merged and deduplicated flowlines successfully.")


# Step 4: 4.6 - Reconstruct the disconnected segments, which gives the final output of the flowline network
def test_reconstruct_disconnected_segments():
    rj.ReconstructDisconnectedSegments(
        unique_id="LINKNO", unique_id_nextDown="DSLINKNO", join_fl=join_fl
    )
    print("Reconstructed disconnected segments successfully.")


# # Vizualization of the flowlines
# def test_vizualization():
#     rj.VizualizeOutputInteractively(
#         join_fl=join_fl,
#         target_fl=target_fl,
#         target_reach_unique_id_field="reach_id",
#         unique_id="LINKNO",
#         join_fl_layer=join_fl_layer,
#         target_fl_layer=target_fl_layer,
#     )
