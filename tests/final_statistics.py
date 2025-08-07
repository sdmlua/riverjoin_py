import riverjoin_py as rj
from pathlib import Path


def test_extraction_performance():
    rj.compare_linelength(
        # identifier="test",    #identifier for the final extracted flowlines layer detection, if passed, it will be used, else it defaults to "join_fl_final_reaches"
        # output_fl=Path("tests/data/output.gpkg"), # Path to the flowline files containing the clipped target flowlines (benchmark).
        # extracted_fl=Path("tests/data/extracted.gpkg"), # Path to the flowline files containing the extracted flowlines with riverjoin framework.
        # output_layer="ClippedFlowlines", # Layer name for the output, if it is GeoPackage layer.
        # extracted_layer="join_fl_final_reaches_test" # Layer name for the extracted flowlines, if it is GeoPackage layer.
    )
    print("Extraction performance test completed successfully.")
