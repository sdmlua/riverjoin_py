import warnings

warnings.simplefilter("ignore")

from riverjoin.modules.project_initialization import setup_project
from riverjoin.modules.setup_hydrofabric import clip_flowlines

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
from riverjoin.modules.traced_downstream_trace_bifurcation import (
    ReconstructDisconnectedBifurcation,
)
from riverjoin.modules.interactive_map import VizualizeOutputInteractively
from riverjoin.modules.compare_linelength import compare_linelength
from riverjoin.modules.attribute_transfer import (
    NodeExtractor,
    JoinNearestFlowLineAttributes,
    AggregateJoinedFlowlines,
)

# utilities
from riverjoin.utilis import FlowlineFieldViewer

# Combined seamless workflow
from riverjoin.combined_workflow import run_riverjoin

__all__ = [
    "setup_project",
    "clip_flowlines",
    "StreamNetworkExtractor",
    "traced_downstream",
    "check_situation",
    "create_nodes",
    "generate_perpendicular_lines",
    "PerpendicularCleaner",
    "SpatialJoinWithPerpendicularlines",
    "merge_and_drop_duplicates",
    "ReconstructDisconnectedSegments",
    "ReconstructDisconnectedBifurcation",
    "VizualizeOutputInteractively",
    "compare_linelength",
    "NodeExtractor",
    "JoinNearestFlowLineAttributes",
    "AggregateJoinedFlowlines",
    "FlowlineFieldViewer",
    "run_riverjoin",
]
