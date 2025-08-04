import os
import numpy as np
import geopandas as gpd
from shapely.geometry import MultiLineString, Point, LineString
from pyproj import CRS
from typing import Optional

from .project_initialization import setup_project

#To calculate the upstreamflowlines along with the extracted flowlines, we need to create nodes at regular intervals for perpendicular flowlines.
class create_nodes:
    """
    Extracts spaced nodes along flowlines at specified intervals.
    - Read `output_reach_layer` from `output_reach_gpkg`.
    - If geographic, reproject to a suitable UTM zone (meters);
       otherwise stay in the native projected CRS.
    - Interpolate points every `spacing` meters along each segment,
       dropping the overlapping boundary point.
    - Drop exact duplicates.
    - If we reprojected in step 2, reproject back to original CRS,
       then write to `output_reach_point_perp_gpkg`/`output_layer`.
    """
    def __init__(
        self,
        target_reach_unique_id_field: str,
        output_reach_layer: Optional[str] = None,
        output_layer: Optional[str] = None,
        identifer: Optional[str] = None,
        spacing: float = 200 #in meters
    ):
    
        self.target_reach_unique_id_field = target_reach_unique_id_field
        self.spacing = spacing
        self.identifier = identifer
        
        #Get the necessary path internally to automate the process
        self.project_paths = setup_project.only_paths()
        self.output_reach_gpkg = self.project_paths.output_reach_gpkg
        self.output_reach_point_perp_gpkg = self.project_paths.output_reach_point_perp_gpkg

        self.output_reach_layer = output_reach_layer or "ClippedFlowlines"
        
        # Output layer name
        if output_layer:
            self.output_layer = output_layer
        else:
            spacing_tag = self.float_to_tag(spacing)
            suffix = f"_{self.identifier}" if self.identifier else ""
            self.output_layer = f"nodes_space_{spacing_tag}m{suffix}"
        
        #run the process
        self.run()

    def run(self):
        self.result = self.extract()

    @staticmethod
    def float_to_tag(x: float) -> str:
        s = f"{x:g}"
        return s.replace(".", "p")

    def _reproject_to_utm(self, gdf: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
        orig_crs = gdf.crs
        if orig_crs.is_geographic:
            minx, miny, maxx, maxy = gdf.total_bounds
            midx, midy = (minx + maxx) / 2, (miny + maxy) / 2
            zone = int((midx + 180) // 6) + 1
            epsg_utm = 32600 + zone if midy >= 0 else 32700 + zone
            return gdf.to_crs(epsg=epsg_utm)
        else:
            return gdf

    def extract(self) -> gpd.GeoDataFrame:
        #Load and clean
        lines = (
            gpd.read_file(self.output_reach_gpkg, layer=self.output_reach_layer)
            .dropna(subset=["geometry"])
            .explode(ignore_index=True)
        )
        orig_crs = lines.crs

        #Reproject if needed
        lines_proj = self._reproject_to_utm(lines)

        #Generate spaced points
        point_records = []
        for row in lines_proj.itertuples():
            geom = row.geometry
            parts = geom.geoms if isinstance(geom, MultiLineString) else [geom]
            for part_idx, seg in enumerate(parts):
                L = seg.length
                if L == 0:
                    continue
                n_steps = max(1, int(np.ceil(L / self.spacing)))
                dists = np.linspace(0, L, n_steps + 1)
                if part_idx > 0:
                    dists = dists[1:]
                for d in dists:
                    pt = seg.interpolate(d)
                    point_records.append({
                        "reach_id": getattr(row, self.target_reach_unique_id_field, None),
                        "geometry": pt
                    })

        pts_proj = gpd.GeoDataFrame(point_records, crs=lines_proj.crs)

        #Drop exact duplicates
        pts_proj = pts_proj.drop_duplicates(subset="geometry").reset_index(drop=True)

        #Save to file
        os.makedirs(os.path.dirname(self.output_reach_point_perp_gpkg), exist_ok=True)
        pts_proj.to_file(
            filename=self.output_reach_point_perp_gpkg,
            layer=self.output_layer,
            driver="GPKG"
        )

        print(f"Generated and wrote {len(pts_proj)} nodes (spacing={self.float_to_tag(self.spacing)}m) to {self.output_reach_point_perp_gpkg}/{self.output_layer}")
        return pts_proj
    
#Create the perpendicular line along the nodes
class generate_perpendicular_line:
    """
    Generates perpendicular lines at regularly spaced nodes on a flowline.

    - Reads nodes from GeoPackage
    - Builds perpendicular lines at each segment
    - Cleans and filters invalid lines
    - Writes output to specified GeoPackage layer
    """

    def __init__(
        self,
        spacing: float = 200,  # in meters
        perp_line_length: float = 600,  # in meters
        identifier: Optional[str] = None,
        nodes_layer: Optional[str] = None,
    ):
        self.identifier = identifier
        
        # nodes layer name
        if nodes_layer:
            self.nodes_layer = nodes_layer
        else:
            spacing_tag = self.float_to_tag(spacing)
            suffix = f"_{self.identifier}" if self.identifier else ""
            self.nodes_layer = f"nodes_space_{spacing_tag}m{suffix}"

        self.spacing = spacing
        self.perp_line_length = perp_line_length

        # Project paths
        self.project_paths = setup_project.only_paths()
        self.nodes_gpkg = self.project_paths.output_reach_point_perp_gpkg
        self.output_gpkg = self.project_paths.output_reach_point_perp_gpkg

        # Output layer name
        self.output_layer = f"perp_lines_len{self.float_to_tag(perp_line_length)}_space{self.float_to_tag(spacing)}m{suffix}"

        self.result = None
        self.run()

    @staticmethod
    def float_to_tag(x: float) -> str:
        return f"{x:g}".replace(".", "p")

    def generate_perpendicular_line(self, node: Point, previous_node: Point) -> Optional[LineString]:
        x1, y1 = previous_node.x, previous_node.y
        x2, y2 = node.x, node.y
        dx, dy = x2 - x1, y2 - y1
        perp_dx, perp_dy = -dy, dx
        norm = np.hypot(perp_dx, perp_dy)
        if norm == 0:
            return None
        perp_dx /= norm
        perp_dy /= norm
        start = (node.x + perp_dx * self.perp_line_length / 2, node.y + perp_dy * self.perp_line_length / 2)
        end = (node.x - perp_dx * self.perp_line_length / 2, node.y - perp_dy * self.perp_line_length / 2)
        return LineString([start, end])

    def run(self):
        self.result = self.extract()

    def extract(self) -> gpd.GeoDataFrame:
        #Read nodes
        nodes = gpd.read_file(self.nodes_gpkg, layer=self.nodes_layer)
        nodes = nodes.dropna(subset=["geometry"])
        nodes = nodes[~nodes.geometry.is_empty]

        #Generate perpendiculars
        perp_lines = []
        for i in range(1, len(nodes)):
            cur = nodes.geometry.iloc[i]
            prev = nodes.geometry.iloc[i - 1]
            line = self.generate_perpendicular_line(cur, prev)
            if line is not None:
                perp_lines.append(line)

        perp_gdf = gpd.GeoDataFrame(geometry=perp_lines, crs=nodes.crs)

        #Filter valid lines
        perp_gdf["geometry"] = perp_gdf["geometry"].apply(self.valid_or_none)
        perp_gdf = perp_gdf.dropna(subset=["geometry"]).reset_index(drop=True)

        #Write output
        os.makedirs(os.path.dirname(self.output_gpkg), exist_ok=True)
        perp_gdf.to_file(
            filename=self.output_gpkg,
            layer=self.output_layer,
            driver="GPKG"
        )

        print(f"Step 4.0.2: Saved {len(perp_gdf)} perpendicular lines to {self.output_gpkg}/{self.output_layer}")
        return perp_gdf

    @staticmethod
    def valid_or_none(geom):
        if geom is not None and geom.is_valid and np.isfinite(geom.length) and geom.length > 0:
            return geom
        return None

#Remove the perpendicular lines which intersect with alteady traced stream networks
class PerpendicularCleaner:
    """
    Removes perpendicular lines that intersect traced flowlines.

    - Reads traced flowlines and perpendicular lines
    - Performs spatial join to find intersections
    - Removes intersecting lines
    - Writes cleaned result to a new layer
    """

    def __init__(
        self,
        spacing: float = 200,  # in meters
        perp_line_length: float = 600,  # in meters
        identifier: Optional[str] = None
    ):
        self.identifier = identifier
        self.spacing = spacing
        self.perp_line_length = perp_line_length
        
        suffix = f"_{self.identifier}" if self.identifier else ""
        self.perp_layer = f"perp_lines_len{self.float_to_tag(perp_line_length)}_space{self.float_to_tag(spacing)}m{suffix}"


        # If user provided an identifier, use it to create unique layer names
        if identifier:
            self.traced_layer = f"join_fl_traced_extracted_reaches_{identifier}"
            self.output_layer = f"perp_lines_notcross_{identifier}"
        else:
            self.traced_layer = "join_fl_traced_extracted_reaches"
            self.output_layer = f"perp_lines_notcross"

        # Get project paths
        self.project_paths = setup_project.only_paths()
        self.output_reach_gpkg = self.project_paths.output_reach_gpkg
        self.output_reach_point_perp_gpkg = self.project_paths.output_reach_point_perp_gpkg

        self.result_layer = None
        self.run()

    def run(self):
        self.result_layer = self.clean()

    @staticmethod
    def float_to_tag(x: float) -> str:
        return f"{x:g}".replace(".", "p")
    
    def clean(self) -> str:
        # Read traced flowlines and perpendicular lines
        traced_gdf = gpd.read_file(self.output_reach_gpkg, layer=self.traced_layer)
        perp_gdf = gpd.read_file(self.output_reach_point_perp_gpkg, layer=self.perp_layer)

        # Align CRS if needed
        if traced_gdf.crs != perp_gdf.crs:
            perp_gdf = perp_gdf.to_crs(traced_gdf.crs)

        # Find intersecting perpendiculars
        joined = gpd.sjoin(
            perp_gdf,
            traced_gdf,
            how="inner",
            predicate="intersects"
        )
        intersecting_idx = joined.index.unique()

        # Drop intersecting lines
        if len(intersecting_idx) > 0:
            perp_notcross_gdf = perp_gdf.drop(index=intersecting_idx)
        else:
            perp_notcross_gdf = perp_gdf.copy()

        # Save cleaned layer
        perp_notcross_gdf.to_file(
            self.output_reach_point_perp_gpkg,
            layer=self.output_layer,
            driver="GPKG"
        )

        print(f"Wrote non‐crossing perpendicular lines to {self.output_reach_point_perp_gpkg}/{self.output_layer}")
        return self.output_layer
