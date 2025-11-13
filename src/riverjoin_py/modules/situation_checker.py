import geopandas as gpd
from typing import Optional

from .project_initialization import setup_project


class check_situation:
    """
    Checks extraction situation for given flowline data.

    - Compares extracted and traced flowlines
    - Identifies if:
        • No intersection (zero extracted)
        • All reaches were already extracted (traced == extracted)
        • More flowlines need to be traced upstream
    Optionally writes final GeoPackage in "all_extracted" case.
    """

    def __init__(
        self,
        identifier: Optional[str] = None,
        write_all_extracted: bool = True,
    ):
        self.identifier = identifier
        self.project_paths = setup_project.only_paths()
        self.extract_stream_gpkg = self.project_paths.output_reach_gpkg
        self.traced_stream_gpkg = self.project_paths.output_reach_gpkg
        self.output_final_reach_gpkg = self.project_paths.output_final_reach_gpkg

        # If user provided an identifier, use it to create unique layer names
        if identifier:
            self.extract_layer = f"join_fl_extracted_reaches_{identifier}"
            self.traced_layer = f"join_fl_traced_extracted_reaches_{identifier}"
        else:
            self.extract_layer = "join_fl_extracted_reaches"
            self.traced_layer = "join_fl_traced_extracted_reaches"

        self.write_all_extracted = write_all_extracted
        self.situation: Optional[str] = None

        # populated during run
        self.extract_gdf = None
        self.traced_gdf = None

        self.run()

    def run(self) -> str:
        self.read_data()
        self.compare_counts()
        return self.situation

    def read_data(self):
        self.extract_gdf = (
            gpd.read_file(self.extract_stream_gpkg, layer=self.extract_layer)
            .drop_duplicates(subset="geometry")
            .reset_index(drop=True)
        )
        self.traced_gdf = (
            gpd.read_file(self.traced_stream_gpkg, layer=self.traced_layer)
            .drop_duplicates(subset="geometry")
            .reset_index(drop=True)
        )
        print(
            f"Read {len(self.extract_gdf)} extracted and {len(self.traced_gdf)} traced flowlines."
        )

    def compare_counts(self):
        count_extract = len(self.extract_gdf)
        count_trace = len(self.traced_gdf)

        if count_extract == 0:
            self.situation = "no_intersection"
            print(
                "There may be no intersection of extracted and target flowlines in this region."
            )
            return

        if count_trace == count_extract:
            self.situation = "all_extracted"
            print("All flowlines were already extracted via buffer method.")

            if self.write_all_extracted:
                output_layer = f"join_fl_final_reaches_{self.identifier}"
                self.extract_gdf.to_file(
                    self.output_final_reach_gpkg,
                    layer=output_layer,
                    driver="GPKG",
                    mode="w",
                )
                print(
                    f"Final flowlines written to {self.output_final_reach_gpkg}/{output_layer}"
                )
            return

        self.situation = "extract_upstream_others"
        print(
            "Upstream and other flowlines still need extraction (Please proceed to Next Step for all extraction)."
        )
