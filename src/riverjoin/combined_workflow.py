"""
This code is the compiled workflow where all the steps are combined into a single script for easier execution.

Author: Supath Dhital, Yixian Chen
Date: Feb 25, 2026
"""

import os
from pathlib import Path
from typing import Optional, Union, List

from riverjoin.modules.project_initialization import setup_project

from riverjoin.modules.setup_hydrofabric import clip_flowlines
from riverjoin.modules.flowlines_buffer import StreamNetworkExtractor
from riverjoin.modules.traced_downstream import traced_downstream
from riverjoin.modules.situation_checker import check_situation
from riverjoin.modules.perpendicularlines import (
    create_nodes,
    generate_perpendicular_lines,
    PerpendicularCleaner,
    SpatialJoinWithPerpendicularlines,
    merge_and_drop_duplicates,
    ReconstructDisconnectedSegments,
)
from riverjoin.modules.compare_linelength import compare_linelength

from riverjoin.modules.attribute_transfer import (
    NodeExtractor,
    JoinNearestFlowLineAttributes,
    AggregateJoinedFlowlines,
)

from riverjoin.modules.bifurcation_detector import BifurcationDetector
from riverjoin.modules.traced_downstream_trace_bifurcation import (
    ReconstructDisconnectedBifurcation,
)


# Combined workflow
class run_riverjoin:
    """
    First it initializes the project structure using setup_project class.
    then Setup the hydrofabric--> which includes clipping the flowlines based on user defined boundary or bbox
    the extract the flowlines with multiple steps including buffer intersection, tracing downstream disconnected segments,
    situation check, creating perpendicular nodes, generating perpendicular lines, cleaning the perpendicular lines,
    spatial join with perpendicular lines, merging and dropping duplicates, reconstructing disconnected segments if any.
    finally visualizing the output interactively.

    And, Finally attribute will be transferred from one network to another.
    """

    def __init__(
        self,
        join_fl: str,
        target_fl: str,
        unique_id: str,
        unique_id_nextDown: str,
        target_reach_unique_id_field: str,
        # Downstream-reach field of target_fl (e.g. "rch_id_dn" in SWORD), used by the
        # bifurcation pass. Can be None (default) for targets without one, e.g. GEOGLOWS.
        target_nextdown_field: Optional[str] = None,
        join_fl_reach_width_field: Optional[
            str
        ] = None,  # Required if run_bifurcation_pass=True
        join_fl_layer: Optional[str] = None,
        target_fl_layer: Optional[str] = None,
        boundary: Optional[str] = None,
        boundary_layer: Optional[str] = None,
        output_clip_layer: Optional[str] = None,
        node_output_layer: Optional[str] = None,
        strm_order_field: Optional[str] = None,
        filter_eqn: Optional[Union[str, List[str]]] = None,
        node_number: Optional[int] = None,
        node_spacing: Optional[float] = None,
        transfer_attributes: bool = True,
        buffer_distance: int = 100,
        spacing_join_fl: float = 500,
        perp_line_length: float = 600,
        min_join_count: int = 5,
        min_strm_order: int = 2,
        run_bifurcation_pass: bool = True,
        width_preview_hops: int = 3,
        width_ratio_threshold: float = 0.5,
        
        # When False (default), the bifurcation pass applies the original
        # skip rule. Set to True to keep every unextracted sibling even if its
        # counterpart was already extracted (skip rule bypassed).
        keep_extracted_siblings: bool = False,

        identifier: Optional[str] = None,
    ):
        self.join_fl = join_fl
        self.target_fl = target_fl
        self.unique_id = unique_id
        self.unique_id_nextDown = unique_id_nextDown
        self.target_reach_unique_id_field = target_reach_unique_id_field
        self.target_nextdown_field = target_nextdown_field
        self.join_fl_reach_width_field = join_fl_reach_width_field
        self.join_fl_layer = join_fl_layer
        self.target_fl_layer = target_fl_layer
        self.boundary = boundary
        self.boundary_layer = boundary_layer
        self.output_clip_layer = output_clip_layer
        self.buffer_distance = buffer_distance
        self.spacing = spacing_join_fl
        self.node_spacing = node_spacing
        self.node_number = node_number
        self.perp_line_length = perp_line_length
        self.node_output_layer = node_output_layer
        self.min_join_count = min_join_count
        self.min_strm_order = min_strm_order
        self.strm_order_field = strm_order_field
        self.filter_eqn = filter_eqn
        self.transfer_attributes = transfer_attributes

        self.run_bifurcation_pass = run_bifurcation_pass
        self.width_preview_hops = width_preview_hops
        self.width_ratio_threshold = width_ratio_threshold
        self.keep_extracted_siblings = keep_extracted_siblings

        self.identifier = identifier

        # Initialize project structure
        self.project_paths = setup_project()
        self.output_fl = self.project_paths.output_reach_gpkg
        self.extracted_fl = self.project_paths.output_final_reach_gpkg

        # Clip flowlines
        clip_flowlines(
            join_fl=self.join_fl,
            target_fl=self.target_fl,
            join_fl_layer=self.join_fl_layer,
            target_fl_layer=self.target_fl_layer,
            boundary=self.boundary,
            boundary_layer=self.boundary_layer,
            output_clip_layer=self.output_clip_layer,
            target_nextdown_field=self.target_nextdown_field,  # only used to warn if the field is missing
        )

        # Buffer intersection
        StreamNetworkExtractor(
            join_fl=self.join_fl,
            unique_id=self.unique_id,
            buffer_distance=self.buffer_distance,
            join_fl_layer=self.join_fl_layer,
            output_clip_layer=self.output_clip_layer,
            identifier=self.identifier,
        )

        # Check the situation of the extraction--> maybe need to terminate the process here if no or all flowlines got extracted!!
        cs = check_situation(
            identifier=self.identifier,
        )

        # Run the next steps or terminate based on situation
        if cs.situation == "extract_upstream_others":
            # tracing the downstream segments
            traced_downstream(
                unique_id=self.unique_id,
                unique_id_nextDown=self.unique_id_nextDown,
                join_fl=self.join_fl,
                join_fl_layer=self.join_fl_layer,
                identifier=self.identifier,
            )

            # create nodes for perpendicular lines for further extraction
            create_nodes(
                target_reach_unique_id_field=self.target_reach_unique_id_field,
                output_clip_layer=self.output_clip_layer,
                identifier=self.identifier,
                spacing=self.spacing,
            )

            # Generate perpendicular lines along the created nodes
            generate_perpendicular_lines(
                spacing=self.spacing,
                perp_line_length=self.perp_line_length,
                identifier=self.identifier,
                node_output_layer=self.node_output_layer,
            )

            # Perpendicular lines cleaning
            PerpendicularCleaner(
                spacing=self.spacing,
                perp_line_length=self.perp_line_length,
                identifier=self.identifier,
            )

            # Spatial join with perpendicular lines
            SpatialJoinWithPerpendicularlines(
                join_fl=self.join_fl,
                unique_id=self.unique_id,
                min_join_count=self.min_join_count,
                min_strm_order=self.min_strm_order,
                join_fl_layer=self.join_fl_layer,
                strm_order_field=self.strm_order_field,
                identifier=self.identifier,
                filter_eqn=self.filter_eqn,
            )

            # Merging and dropping duplicates
            merge_and_drop_duplicates(
                join_fl=self.join_fl,
                join_fl_layer=self.join_fl_layer,
                identifier=self.identifier,
            )

            # Reconstructing disconnected segments if any
            ReconstructDisconnectedSegments(
                unique_id=self.unique_id,
                unique_id_nextDown=self.unique_id_nextDown,
                join_fl=self.join_fl,
                join_fl_layer=self.join_fl_layer,
                identifier=self.identifier,
            )

            # Compare the basic statistics of line length between the extracted and target flowlines
            compare_linelength(
                identifier=self.identifier,
                output_fl=self.output_fl,
                extracted_fl=self.extracted_fl,
                output_layer=self.output_clip_layer,
            )

            # Transfer the attribute from one network to another
            if self.transfer_attributes:
                NodeExtractor(
                    target_network_unique_id_field=self.unique_id,
                    identifier=self.identifier,
                    spacing=self.node_spacing,
                    node_number=self.node_number,
                )

                JoinNearestFlowLineAttributes(
                    target_network_unique_id_field=self.unique_id,
                    identifier=self.identifier,
                )

                AggregateJoinedFlowlines(
                    target_network_unique_id_field=self.unique_id,
                    join_network_unique_id_field=self.target_reach_unique_id_field,
                    identifier=self.identifier,
                )

            # Conditional bifurcation pass (detect --> reconstruct --> compare --> re-transfer)
            if self.run_bifurcation_pass:
                self._run_bifurcation_pass()
            else:
                print("\nBifurcation pass disabled (run_bifurcation_pass=False).")

        else:
            id_msg = f" for {self.identifier}" if self.identifier is not None else ""
            print(f"Terminating further processing as '{cs.situation}'{id_msg}.")

    def _run_bifurcation_pass(self):
        """
        If the join flowlines contain bifurcations (multi-valued nextDown),
        reconstruct with width-pruned tracing, compare line lengths, then
        re-run attribute transfer on the updated final layer.
        """

        if not self.run_bifurcation_pass:
            return

        # Detect bifurcations on the *join* network (the source you trace on)
        detector = BifurcationDetector(
            gpkg_path=self.join_fl,
            unique_id_nextDown=self.unique_id_nextDown,
            layer=self.join_fl_layer,
        )
        if not detector.has_bifurcations():
            print("\nNo bifurcations detected; skipping bifurcation reconstruction.")
            return

        print(
            f"\nDetected {detector.count_bifurcations()} bifurcation rows → running reconstruction…"
        )

        if not self.transfer_attributes:
            print(
                "Skipping bifurcation reach extraction (set transfer_attributes=True; requires the transferred-attributes layer)."
            )
            return

        # Reconstruct with new class
        ReconstructDisconnectedBifurcation(
            unique_id=self.unique_id,
            unique_id_nextDown=self.unique_id_nextDown,
            join_fl=self.join_fl,
            target_nextdown_field=self.target_nextdown_field,
            join_fl_reach_width_field=self.join_fl_reach_width_field,  # can be None if user doesn't want to use width-based pruning, or if the field is not available in the dataset.
            width_preview_hops=self.width_preview_hops,
            width_ratio_threshold=self.width_ratio_threshold,
            keep_extracted_siblings=self.keep_extracted_siblings, # False (default): apply the target-based skip rule; True: keep every unextracted sibling.
            join_fl_layer=self.join_fl_layer,
            identifier=self.identifier,
            # width_preview_hops and width_ratio_threshold will use defaults (3, 0.5)
        )

        # 3) Compare line lengths again (the final reach layer just got replaced)
        compare_linelength(
            identifier=self.identifier,
            output_fl=self.output_fl,
            extracted_fl=self.extracted_fl,
            output_layer=self.output_clip_layer,
        )

        # Re-run attribute transfer against the UPDATED final layer
        if self.transfer_attributes:
            NodeExtractor(
                target_network_unique_id_field=self.unique_id,
                identifier=self.identifier,
                spacing=self.node_spacing,
                node_number=self.node_number,
            )

            JoinNearestFlowLineAttributes(
                target_network_unique_id_field=self.unique_id,
                identifier=self.identifier,
            )

            AggregateJoinedFlowlines(
                target_network_unique_id_field=self.unique_id,
                join_network_unique_id_field=self.target_reach_unique_id_field,
                identifier=self.identifier,
            )

        print("Bifurcation pass complete (reconstruction and re-transfer).")
