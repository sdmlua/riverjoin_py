import riverjoin_py as rj
from pathlib import Path

#testing the extraction performance
def test_nodeextractor():
    rj.NodeExtractor(
        target_reach_unique_id_field = "reach_id",
        output_layer = None,    # Output layer name to create/overwrite in the output GPKG.
        identifier = None,      # Identifier for the geopackage layer detection and writing new layer with this identifier
        spacing = None,         # Distance between consecutive nodes (must not be used with node_number).
        node_number = None,     # Number of nodes to generate per feature (>=3; must not be used with spacing).
    )
    print("Node extraction test completed successfully.")
    