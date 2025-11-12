import riverjoin_py as rj
from pathlib import Path


# testing the node generation along to start the transfer of the attributes
def test_nodeextractor():
    rj.NodeExtractor(
        target_network_unique_id_field="LINKNO",
        target_network_gpkg = None,  # Path to the target flowlines geopackage file that user want to add attribute from some else network. If None, by default it uses the extracted flowine in prior steps.
        target_network_layer = None,  # Layer name of the target flowlines geopackage file.
        output_layer=None,  # Output layer name to create/overwrite in the output GPKG to save created notdes along the extracted flowlines.
        identifier=None,  # Identifier for the geopackage layer detection and writing new layer with this identifier

        #If both spacing and node_number is None, default node number = 5/reach will be used.
        spacing=None,  # Distance between consecutive nodes (must not be used with node_number).
        node_number=None,  # Number of nodes to generate per feature (>=3; must not be used with spacing).
    )
    print("Node extraction test completed successfully.")

# Get the attribute of the nearest flowline using nodes
def test_join_nearest_flowline():
    rj.JoinNearestFlowLineAttributes(
        target_network_unique_id_field="LINKNO",
        identifier=None,  # Identifier for the geopackage layer detection and writing new layer with this identifier
        
        # Path to the join network (going to added into the target flowline) flowlines geopackage
        # file that user wants to transfer attributes to target_network. It will be None if target_network_gpkg
        # is also None in the previous step, then it will use the extracted flowline as target_network, and its unique identifier
        # will be copied to another network.

        # These join_network, target_network gpkg and layer is if users wants some bidirectional or
        # change the direction of attribute transfer rather than default then only used
        join_network_gpkg=None,  
        target_network_gpkg=None,
        join_network_layer=None,
        target_network_layer=None,
        output_nodes_layer = None,  # Output layer name to create/overwrite in the output GPKG to save created nodes along the extracted flowlines.
        output_flowlines_layer=None,  # Output layer name to create/overwrite in the output GPKG to save the target flowlines with new attributes.
    )


#Test function for the final transfer the single attribute on counts
def test_aggregate_join_flowline():
    rj.AggregateJoinedFlowlines(
        target_network_unique_id_field="LINKNO",
        join_network_unique_id_field="reach_id", #Unique ID field name in the join network flowlines- where attributes are coming to.

        identifier=None,  # Identifier for the geopackage layer detection and writing new layer with this identifier 
        output_flowlines_layer=None,  # It is same as above in JoinNearestFlowLineAttributes, it is optional incase user provide some unique name
        output_aggregated_layer=None,  # Name of the new field to store the aggregated values, if None, it will be "join_fl_final_reaches_aggregatedAttr"
    )