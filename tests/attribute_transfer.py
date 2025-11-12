import riverjoin_py as rj
from pathlib import Path


# testing the node generation along to start the transfer of the attributes
def test_nodeextractor():
    rj.NodeExtractor(
        extracted_reach_unique_id_field="LINKNO",
        output_layer=None,  # Output layer name to create/overwrite in the output GPKG to save created notdes along the extracted flowlines.
        identifier=None,  # Identifier for the geopackage layer detection and writing new layer with this identifier

        #If both spacing and node_number is None, default node number = 5/reach will be used.
        spacing=None,  # Distance between consecutive nodes (must not be used with node_number).
        node_number=None,  # Number of nodes to generate per feature (>=3; must not be used with spacing).
    )
    print("Node extraction test completed successfully.")

# Get the attribute of the nearest flowline using nodes
def test_join_nearest_flowline():
    