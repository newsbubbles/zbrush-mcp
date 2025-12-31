"""ZBrush MCP client modules."""

from .bridge import (
    ZBrushBridge,
    SocketBridge,
    FileBridge,
    BatchBridge,
    BridgeError,
    create_bridge,
)
from .scene import SceneModule
from .subtool import SubtoolModule
from .transform import TransformModule
from .sculpting import SculptingModule
from .mesh import MeshModule
from .masking import MaskingModule
from .material import MaterialModule
from .render import RenderModule
from .timeline import TimelineModule
from .batch import BatchModule

__all__ = [
    # Bridge
    "ZBrushBridge",
    "SocketBridge",
    "FileBridge",
    "BatchBridge",
    "BridgeError",
    "create_bridge",
    # Modules
    "SceneModule",
    "SubtoolModule",
    "TransformModule",
    "SculptingModule",
    "MeshModule",
    "MaskingModule",
    "MaterialModule",
    "RenderModule",
    "TimelineModule",
    "BatchModule",
]
