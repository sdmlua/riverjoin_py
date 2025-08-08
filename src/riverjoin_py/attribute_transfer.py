import os
import numpy as np
import geopandas as gpd
from typing import Optional, Tuple
from shapely.geometry import MultiLineString
from shapely.ops import linemerge

from .project_initialization import setup_project

class NodeExtractor:
    """
    Generate evenly spaced (or fixed-count) nodes along target flowlines and write to GPKG.
    Two mutually-exclusive modes:
    - spacing: place nodes every <spacing> units along each feature (min 3 nodes/feature)
    - node_number: place exactly <node_number> nodes per feature (>=3)

    If the input CRS is geographic (lat/lon), features are automatically reprojected to
    an appropriate UTM zone for distance-based interpolation, and then reprojected back.
    Multipart lines are merged per feature.

    Parameters
    ----------
    target_reach_gpkg : str
        Path to the input GeoPackage containing the target flowlines.
    target_reach_layer : str
        Layer name of the target flowlines in `target_reach_gpkg`.
    target_reach_unique_id_field : str
        Attribute/column name to carry through to the output points.
    output_final_reach_joined_gpkg : str
        Path to the output GeoPackage to write generated nodes.
    output_layer : str
        Output layer name to create/overwrite in the output GPKG.
    spacing : Optional[float], default=None
        Distance between consecutive nodes (must not be used with node_number).
    node_number : Optional[int], default=None
        Number of nodes to generate per feature (>=3; must not be used with spacing).
    """

    def __init__(
        self,
        target_reach_unique_id_field: str,
        output_layer: Optional[str] = None,
        identifier: Optional[str] = None,
        spacing: Optional[float] = None,
        node_number: Optional[int] = None,  
    ):
        self.project_paths = setup_project.only_paths()
        self.target_reach_gpkg = self.project_paths.output_final_reach_gpkg
        self.output_final_reach_joined_gpkg = self.project_paths.output_final_reach_joined_gpkg
        self.target_reach_unique_id_field = target_reach_unique_id_field
        self.spacing = spacing
        self.node_number = node_number
        self.output_layer = output_layer

        if identifier:
            self.target_reach_layer = f"join_fl_final_reaches_{identifier}"
            self.output_layer = f"join_fl_final_reaches_nodes_{identifier}"
        else:
            self.target_reach_layer = "join_fl_final_reaches"
            self.output_layer = "join_fl_final_reaches_nodes"

        # Internal state
        self.orig_crs = None
        self.need_reproject_back = False
        self.validate_mode_types()
        
        self.run()
        
    def run(self) -> gpd.GeoDataFrame:
        """
        Execute the whole pipeline:
         - Read target flowlines
         - Merge multipart geom into single LineString per feature
         - Reproject to UTM if needed
         - Generate nodes (by spacing or fixed count)
         - Reproject back (if needed) and save to GPKG
        Returns
        -------
        gpd.GeoDataFrame
            Generated points in the original CRS (same as input layer).
        """
        lines = self.load_and_prepare_lines()
        lines_proj = self.project_to_utm(lines)
        pts_proj = self.generate_points(lines_proj)
        pts = self.project_back(pts_proj)
        self.write_output(pts)
        mode = "spacing→nodes" if self.spacing is not None else "fixed nodes"
        print(
            f"Generated and wrote {len(pts)} nodes ({mode}) "
            f"to {self.output_final_reach_joined_gpkg}/{self.output_layer}"
        )
        return pts

    # Validation helpers
    def validate_mode_types(self) -> None:
        """Ensure that exactly one of (spacing, node_number) is provided and valid."""
        if self.spacing is None and self.node_number is None:
            self.node_number = 5

        if self.spacing is not None and self.node_number is not None:
            raise ValueError(
                "Specify exactly one of `spacing` or `node_number`, not both. "
                f"spacing={self.spacing!r}, node_number={self.node_number!r}"
            )

        if self.spacing is not None:
            if not isinstance(self.spacing, (int, float)):
                raise TypeError(
                    f"`spacing` must be numeric (int or float), got {type(self.spacing).__name__}."
                )
            if self.spacing <= 0:
                raise ValueError("`spacing` must be > 0.")

        if self.node_number is not None:
            if not isinstance(self.node_number, int):
                raise TypeError(
                    f"`node_number` must be an integer, got {type(self.node_number).__name__}."
                )
            if self.node_number < 3:
                raise ValueError("`node_number` must be at least 3.")

    # IO and projection helpers
    def load_and_prepare_lines(self) -> gpd.GeoDataFrame:
        """Read line layer, drop empty geometries, and merge multipart lines."""
        lines = (
            gpd.read_file(self.target_reach_gpkg, layer=self.target_reach_layer)
              .dropna(subset=["geometry"])
        )
        self._orig_crs = lines.crs

        # Merge MultiLineString parts into a single LineString per feature
        lines["geometry"] = lines.geometry.apply(
            lambda g: linemerge(g) if isinstance(g, MultiLineString) else g
        )
        return lines

    def utm_epsg_for_bounds(self, bounds: Tuple[float, float, float, float]) -> int:
        """
        Compute a UTM EPSG code for the layer bounds (in lon/lat).
        Picks zone using centroid longitude; hemisphere by centroid latitude.
        """
        minx, miny, maxx, maxy = bounds
        midx, midy = (minx + maxx) / 2.0, (miny + maxy) / 2.0
        zone = int((midx + 180) // 6) + 1
        return 32600 + zone if midy >= 0 else 32700 + zone

    def project_to_utm(self, lines: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
        """Project to UTM if original CRS is geographic to enable distance-based interpolation."""
        if self._orig_crs is not None and getattr(self._orig_crs, "is_geographic", False):
            epsg_utm = self.utm_epsg_for_bounds(lines.total_bounds)
            lines_proj = lines.to_crs(epsg=epsg_utm)
            self._need_reproject_back = True
            return lines_proj
        else:
            self._need_reproject_back = False
            return lines

    def project_back(self, pts_proj: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
        """Reproject generated points back to the original CRS if we projected to UTM."""
        if self._need_reproject_back and self._orig_crs is not None:
            return pts_proj.to_crs(self._orig_crs)
        return pts_proj

    def write_output(self, pts: gpd.GeoDataFrame) -> None:
        """Write generated points to the specified GeoPackage/layer."""
        # Ensure output folder exists (commented out in your original; enable here)
        out_dir = os.path.dirname(self.output_final_reach_joined_gpkg)
        if out_dir:
            os.makedirs(out_dir, exist_ok=True)

        pts.to_file(
            filename=self.output_final_reach_joined_gpkg,
            layer=self.output_layer,
            driver="GPKG",
        )
        
    # Core generation
    def generate_points(self, lines_proj: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
        """Interpolate points along each feature using the chosen mode."""
        records = []
        for row in lines_proj.itertuples():
            seg = row.geometry
            if seg is None:
                continue

            L = seg.length
            if not L or L == 0:
                continue

            # Determine number of nodes for this feature
            if self.spacing is not None:
                q = L / self.spacing
                
                # Ensure at least 3 nodes per feature even for short segments
                n = int(np.floor(q)) + 1 if q >= 3 else 3
            else:
                n = self.node_number

            # Interpolate points at linearly spaced fractions (including endpoints)
            fracs = np.linspace(0.0, 1.0, n)
            for f in fracs:
                pt = seg.interpolate(f * L)
                records.append(
                    {
                        f"{self.target_reach_unique_id_field}": getattr(
                            row, self.target_reach_unique_id_field, None
                        ),
                        "geometry": pt,
                    }
                )

        return gpd.GeoDataFrame(records, crs=lines_proj.crs)