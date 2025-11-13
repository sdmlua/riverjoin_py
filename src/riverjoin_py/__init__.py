import warnings

warnings.simplefilter("ignore")

from riverjoin_py.modules.project_initialization import setup_project
from riverjoin_py.modules.setup_hydrofabric import clip_flowlines

from riverjoin_py.modules.project_initialization import setup_project
from riverjoin_py.modules.setup_hydrofabric import clip_flowlines
from riverjoin_py.modules.flowlines_buffer import StreamNetworkExtractor
from riverjoin_py.modules.traced_downstream import traced_downstream
from riverjoin_py.modules.situation_checker import check_situation
from riverjoin_py.modules.perpendicularlines import (
    create_nodes,
    generate_perpendicular_lines,
    PerpendicularCleaner,
    SpatialJoinWithPerpendicularlines,
    merge_and_drop_duplicates,
    ReconstructDisconnectedSegments,
)
from riverjoin_py.modules.interactive_map import VizualizeOutputInteractively
from riverjoin_py.modules.compare_linelength import compare_linelength
from riverjoin_py.modules.attribute_transfer import (
    NodeExtractor,
    JoinNearestFlowLineAttributes,
    AggregateJoinedFlowlines,
)


# utilities
from riverjoin_py.utilis import FlowlineFieldViewer

# Combined seamless workflow
from riverjoin_py.combined_workflow import run_riverjoin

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
    "VizualizeOutputInteractively",
    "compare_linelength",
    "NodeExtractor",
    "JoinNearestFlowLineAttributes",
    "AggregateJoinedFlowlines",
    "FlowlineFieldViewer",
    "run_riverjoin",
]
