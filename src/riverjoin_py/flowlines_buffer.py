import os
import geopandas as gpd
from shapely.geometry import LineString
from typing import Optional, Union

from .project_initialization import setup_project

class StreamNetworkExtractor:
    """
    Extracts join flowlines whose midpoints lie within a buffer
    around target flowlines (e.g., SWORD). Writes midpoints, buffer,
    and extracted reaches to GeoPackage layers.
    unique_id = This is the unique identifier for the join flowline which have downstream flow lines dataset as well
    buffer_distance = Distance in meters to buffer the target flowlines
    join_fl_layer = Layer name of the join flowlines (if GPKG or GDB)
    target_fl_layer = Layer name of the target flowlines (if GPKG or GDB)
    identifier = Optional identifier to append to output layer names for clarity
    """

    def __init__(
        self,
        join_fl: str,
        target_fl: str,
        unique_id: str,
        buffer_distance: int = 100,
        join_fl_layer: Optional[str] = None,
        target_fl_layer: Optional[str] = None,
        identifier: Optional[str] = None
    ):
        self.join_fl = join_fl
        self.join_fl_layer = join_fl_layer
        self.target_fl = target_fl
        self.target_fl_layer = target_fl_layer
        self.unique_id = unique_id
        self.buffer_distance = buffer_distance
        self.identifier = identifier

        #get the directory of output geopackage files from the project initilization module
        self.project_paths = setup_project.only_paths()
        self.output_reach_gpkg = self.project_paths.output_reach_gpkg
        self.output_reach_buffer_gpkg = self.project_paths.output_reach_buffer_gpkg
        self.output_point_gpkg = self.project_paths.output_point_gpkg

        #Run the code
        self.run()

    def run(self) -> gpd.GeoDataFrame:
        self.read_data()
        self.ensure_crs()
        self.compute_midpoints()
        self.write_midpoints()
        self.buffer_target_flowlines()
        self.write_buffer()
        self.extract_within_buffer()
        self.write_extracted()
        return self.extracted

    def read_data(self):
        self.join_fl = gpd.read_file(self.join_fl, layer=self.join_fl_layer)
        self.target_fl = gpd.read_file(self.target_fl, layer=self.target_fl_layer)

    def ensure_crs(self):
        if not self.target_fl.crs.is_projected:
            minx, miny, maxx, maxy = self.target_fl.total_bounds
            midx, midy = (minx + maxx) / 2, (miny + maxy) / 2
            zone = int((midx + 180) // 6) + 1
            epsg_utm = 32600 + zone if midy >= 0 else 32700 + zone
            self.target_fl = self.target_fl.to_crs(epsg=epsg_utm)
            print(f"Target flowlines reprojected to UTM zone EPSG:{epsg_utm}")

        # Reproject join_fl to match target_fl
        self.join_fl = self.join_fl.to_crs(self.target_fl.crs)

    def compute_midpoints(self):
        def midpoint_of_line(geom):
            if geom.geom_type == "MultiLineString":
                line = list(geom.geoms)[0]
            else:
                line = geom
            return line.interpolate(0.5, normalized=True)

        midpoints = self.join_fl.geometry.apply(midpoint_of_line)
        self.midpoints_gdf = gpd.GeoDataFrame(
            {self.unique_id: self.join_fl[self.unique_id], "orig_index": self.join_fl.index},
            geometry=midpoints,
            crs=self.join_fl.crs
        )

    def write_midpoints(self):
        if self.identifier:
            mid_layer = f"join_fl_midpoints_{self.identifier}"
        else:
            mid_layer = f"join_fl_midpoints"

        self.midpoints_gdf.to_file(
            self.output_point_gpkg,
            layer=mid_layer,
            driver="GPKG",
            mode="w"
        )

    def buffer_target_flowlines(self):
        # Clean target geometries
        self.target_fl = self.target_fl[~self.target_fl.geometry.is_empty & self.target_fl.geometry.notnull()].copy()
        self.target_fl["geometry"] = self.target_fl.geometry.buffer(0)
        self.buffered = self.target_fl.copy()
        self.buffered["geometry"] = self.buffered.geometry.buffer(self.buffer_distance)

    def write_buffer(self):
        buf_layer = f"target_fl_buffer_{int(self.buffer_distance)}m"
        self.buffered.to_file(
            self.output_reach_buffer_gpkg,
            layer=buf_layer,
            driver="GPKG",
            mode="w"
        )

    def extract_within_buffer(self):
        selected = gpd.sjoin(self.midpoints_gdf, self.buffered, how="inner", predicate="within")
        indices = selected["orig_index"].unique()
        self.extracted = self.join_fl.loc[indices].copy()

    def write_extracted(self):
        if self.identifier:
            extracted_layer = f"join_fl_extracted_reaches_{self.identifier}"
        else:
            extracted_layer = f"join_fl_extracted_reaches"
        self.extracted.to_file(
            self.output_reach_gpkg,
            layer=extracted_layer,
            driver="GPKG",
            mode="w"
        )
        print(f"Extracted flowlines saved to {self.output_reach_gpkg}/{extracted_layer}")
