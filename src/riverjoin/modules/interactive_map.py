import os
import io
import geopandas as gpd
import shapely
import fiona
import folium
import contextlib
from typing import Optional

from .project_initialization import setup_project
from .situation_checker import check_situation


class VizualizeOutputInteractively:
    """
    Interactive display of flowlines by situation, with custom styling.
    Saves map as HTML and optionally returns the Folium map object.

    Whatever the output in any steps, pass that layer, it will be vizualize the output interactively.

    To keep the HTML map light, every layer is simplified (in meters, so it works
    for both projected and geographic data), keeps only the column shown in its
    tooltip, and has its coordinates rounded to about 0.1 m.

    simplify_tolerance (default 1000):
        Simplification of the background join flowlines, in meters.
    layer_simplify_tolerance (default 10):
        Simplification of all other layers (target, extracted, traced,
        perpendicular lines), in meters. Use 0 to draw them at full detail.
    tiles (default "Esri.WorldGrayCanvas"):
        Basemap: any name known to xyzservices/folium (e.g. "OpenStreetMap",
        "Esri.WorldImagery") or a tile URL. CARTO basemaps such as
        "cartodbpositron" now need a CARTO API key.
    """

    def __init__(
        self,
        join_fl: str,
        target_fl: str,
        simplify_tolerance: float = 1000,
        output_clip_layer: Optional[str] = None,
        target_reach_unique_id_field: Optional[str] = None,
        identifier: Optional[str] = None,
        unique_id: Optional[str] = None,
        join_fl_layer: Optional[str] = None,
        target_fl_layer: Optional[str] = None,
        layer_simplify_tolerance: float = 10,
        tiles: str = "Esri.WorldGrayCanvas",
    ):
        self.join_fl = join_fl
        self.join_fl_layer = join_fl_layer
        self.target_fl = target_fl
        self.target_fl_layer = target_fl_layer

        self.output_clip_layer = output_clip_layer or "ClippedFlowlines"

        # Importing paths from the project setup module
        self.project_paths = setup_project.only_paths()
        self.output_reach_gpkg = self.project_paths.output_reach_gpkg
        self.output_final_reach_gpkg = self.project_paths.output_final_reach_gpkg
        self.output_reach_point_perp_gpkg = (
            self.project_paths.output_reach_point_perp_gpkg
        )
        self.target_reach_unique_id_field = target_reach_unique_id_field
        self.identifier = identifier
        self.unique_id = unique_id
        self.simplify_tolerance = simplify_tolerance
        self.layer_simplify_tolerance = layer_simplify_tolerance
        self.tiles = tiles

        # Derived layer names
        if identifier:
            self.perp_filtered = (
                f"orig_join_perp_notcross_intersected_filtered_{identifier}"
            )
            self.perp_notcross = f"perp_lines_notcross_{identifier}"
            self.traced_layer = f"join_fl_traced_extracted_reaches_{identifier}"
            self.final_layer = f"join_fl_final_reaches_{identifier}"
        else:
            self.perp_filtered = "orig_join_perp_notcross_intersected_filtered"
            self.perp_notcross = "perp_lines_notcross"
            self.traced_layer = "join_fl_traced_extracted_reaches"
            self.final_layer = "join_fl_final_reaches"

        # Get the situation
        if identifier:
            with contextlib.redirect_stdout(io.StringIO()):
                self.situation = check_situation(identifier=identifier).situation
        else:
            with contextlib.redirect_stdout(io.StringIO()):
                self.situation = check_situation().situation

        self.map = None  # Will store folium map

        # Deciding which visualization to run
        if self.situation:
            self.run_situation()
        else:
            self.visualize_join_and_target()

    @staticmethod
    def _slim(gdf: gpd.GeoDataFrame, keep_col: Optional[str], tolerance_m: float) -> gpd.GeoDataFrame:
        """
        Make a layer light for the HTML map: keep only `keep_col` (the tooltip
        column), simplify by `tolerance_m` meters (in Web Mercator), convert to
        EPSG:4326 and round coordinates to 1e-6 degrees (about 0.1 m).
        """
        cols = [keep_col] if keep_col and keep_col in gdf.columns else []
        gdf = gdf[cols + [gdf.geometry.name]]
        gdf = gdf[gdf.geometry.notna() & ~gdf.geometry.is_empty]
        if gdf.crs is None:
            return gdf
        if tolerance_m:
            gdf = gdf.to_crs(3857)
            gdf = gdf.set_geometry(
                gdf.geometry.simplify(tolerance_m, preserve_topology=True)
            )
        gdf = gdf.to_crs(4326)
        if hasattr(shapely, "set_precision"):  # shapely >= 2.0
            gdf = gdf.copy()
            gdf[gdf.geometry.name] = gpd.GeoSeries(
                shapely.set_precision(gdf.geometry.values, 1e-6),
                index=gdf.index,
                crs=gdf.crs,
            )
        return gdf[~gdf.geometry.is_empty]

    @staticmethod
    def _tooltip(gdf: gpd.GeoDataFrame, col: Optional[str]):
        """Tooltip column if present, else no tooltip."""
        return col if col and col in gdf.columns else False

    def _read_target(self) -> gpd.GeoDataFrame:
        available_layers = fiona.listlayers(self.target_fl)
        if self.target_fl_layer and self.target_fl_layer in available_layers:
            return gpd.read_file(self.target_fl, layer=self.target_fl_layer)
        return gpd.read_file(self.target_fl)

    def _read_join_background(self) -> gpd.GeoDataFrame:
        if self.join_fl_layer is None:
            join_gdf = gpd.read_file(self.join_fl)
        else:
            join_gdf = gpd.read_file(self.join_fl, layer=self.join_fl_layer)
        return self._slim(join_gdf, self.unique_id, self.simplify_tolerance)

    def _add_layer(self, gdf, name, color, weight, tooltip_col):
        """Add one slimmed layer to the map (creating the map with the basemap if needed)."""
        gdf = self._slim(gdf, tooltip_col, self.layer_simplify_tolerance)
        kwargs = dict(
            name=name,
            color=color,
            style_kwds={"weight": weight},
            tooltip=self._tooltip(gdf, tooltip_col),
        )
        if self.map is None:
            self.map = gdf.explore(tiles=self.tiles, **kwargs)
        else:
            gdf.explore(m=self.map, **kwargs)

    def _add_join_background(self, name):
        join_simp = self._read_join_background()
        join_simp.explore(
            m=self.map,
            name=name,
            color="#732600",
            style_kwds={"weight": 0.5},
            tooltip=self._tooltip(join_simp, self.unique_id),
        )

    def visualize_join_and_target(self):
        """Simplified display when no situation is found."""
        # Base map
        self._add_layer(
            self._read_target(), "Target flowlines", "#73B2FF", 6,
            self.target_reach_unique_id_field,
        )
        self._add_join_background("Join flowlines")

        folium.LayerControl(collapsed=False).add_to(self.map)
        self.save_map()

    # Read and simplify join flowlines
    def run_situation(self):
        # Render based on situation
        if self.situation == "no_intersection":
            self._add_layer(
                self._read_target(), "Target flowlines", "#73B2FF", 6,
                self.target_reach_unique_id_field,
            )
            self._add_join_background("Join (simplified)")

        # elif self.situation == "all_extracted":
        #     self.map = gpd.read_file(
        #         self.output_reach_gpkg, layer=self.output_clip_layer
        #     ).explore(tiles="cartodbpositron", name="Clipped target", **base_kwargs)
        #     join_simp.explore(
        #         m=self.map,
        #         name="Join (simplified)",
        #         color="#732600",
        #         style_kwds={"weight": 0.5},
        #         tooltip=self.unique_id,
        #     )
        #     gpd.read_file(self.output_final_reach_gpkg, layer=self.final_layer).explore(
        #         m=self.map,
        #         name="Final reaches",
        #         color="#E64C00",
        #         style_kwds={"weight": 3},
        #         tooltip=self.unique_id,
        #     )

        elif self.situation == "extract_upstream_others":
            self._add_layer(
                gpd.read_file(self.output_reach_gpkg, layer=self.output_clip_layer),
                "Clipped target", "#73B2FF", 6, self.target_reach_unique_id_field,
            )
            self._add_join_background("Join (simplified)")
            self._add_layer(
                gpd.read_file(self.output_reach_point_perp_gpkg, layer=self.perp_notcross),
                "Perp notcross", "#000000", 1, None,
            )
            self._add_layer(
                gpd.read_file(self.output_final_reach_gpkg, layer=self.final_layer),
                "Final reaches", "#E64C00", 3, self.unique_id,
            )
            self._add_layer(
                gpd.read_file(self.output_reach_point_perp_gpkg, layer=self.perp_filtered),
                "Perp filtered", "yellow", 3, self.unique_id,
            )
            self._add_layer(
                gpd.read_file(self.output_reach_gpkg, layer=self.traced_layer),
                "Traced reaches", "#005CE6", 3, self.unique_id,
            )
        else:
            raise ValueError(f"Unknown situation: {self.situation!r}")

        # Add layer control
        folium.LayerControl(collapsed=False).add_to(self.map)

        # Save the map
        self.save_map()

    # Build filename parts dynamically
    def save_map(self):
        filename_parts = ["output_interactive_map"]

        if getattr(self, "situation", None):
            filename_parts.append(self.situation)
        if getattr(self, "identifier", None):
            filename_parts.append(self.identifier)

        out_path = "RiverJoin/" + "_".join(filename_parts) + ".html"

        self.map.save(out_path)
        print(f"Interactive map saved to {os.path.abspath(out_path)}")
        return self.map
