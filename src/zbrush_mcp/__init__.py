"""ZBrush MCP - Model Context Protocol server for ZBrush.

This package provides programmatic control of ZBrush through the MCP protocol,
allowing AI agents to interact with ZBrush for 3D modeling tasks.

Main components:
- ZBrushClient: Main client for ZBrush operations
- ConnectionConfig: Configuration for ZBrush connection
- BridgeMode: Communication mode (socket, file, batch)
- Models: Pydantic models for all request/response types

Example:
    from zbrush_mcp import ZBrushClient, ConnectionConfig, BridgeMode
    
    async def main():
        config = ConnectionConfig(bridge_mode=BridgeMode.SOCKET)
        async with ZBrushClient(config) as client:
            info = await client.get_info()
            print(f"Connected to ZBrush {info.version}")
"""

from .client import ZBrushClient, get_config_from_env
from .models import (
    # Enums
    BridgeMode,
    BrushType,
    ExportFormat,
    ImageFormat,
    MapType,
    # Base models
    ZBrushResponse,
    Vector3,
    Color,
    StrokePoint,
    # Scene models
    NewDocumentRequest,
    LoadProjectRequest,
    SaveProjectRequest,
    DocumentSettingsRequest,
    DocumentInfo,
    # Subtool models
    SubtoolInfo,
    ListSubtoolsRequest,
    ListSubtoolsResponse,
    SelectSubtoolRequest,
    CreateSubtoolRequest,
    DuplicateSubtoolRequest,
    DeleteSubtoolRequest,
    SubtoolVisibilityRequest,
    RenameSubtoolRequest,
    # Transform models
    TransformInfo,
    GetTransformRequest,
    SetTransformRequest,
    MoveRequest,
    RotateRequest,
    ScaleRequest,
    # Sculpting models
    SelectBrushRequest,
    BrushSettingsRequest,
    BrushSettings,
    PerformStrokeRequest,
    PerformStrokesRequest,
    # Mesh models
    SubdivideRequest,
    DecimateRequest,
    MeshInfo,
    GetMeshInfoRequest,
    DynameshRequest,
    ZRemesherRequest,
    # Masking models
    MaskAllRequest,
    ClearMaskRequest,
    InvertMaskRequest,
    MaskByFeatureRequest,
    BlurMaskRequest,
    SharpenMaskRequest,
    GrowMaskRequest,
    ShrinkMaskRequest,
    # Material models
    ApplyMaterialRequest,
    FillColorRequest,
    GenerateMapRequest,
    GenerateMapResponse,
    # Render models
    RenderBPRRequest,
    ExportViewportRequest,
    ViewportImageResponse,
    ExportMeshRequest,
    # Timeline models
    TimelineInfo,
    SetTimelineFrameRequest,
    CreateKeyframeRequest,
    DeleteKeyframeRequest,
    RenderTurntableRequest,
    # Batch models
    BatchDecimateRequest,
    BatchExportRequest,
    BatchOperationResult,
    BatchSubdivideRequest,
    BatchApplyMaterialRequest,
    # Connection models
    ZBrushInfo,
    ConnectionConfig,
)
from .modules import BridgeError

__version__ = "0.1.0"
__all__ = [
    # Main client
    "ZBrushClient",
    "get_config_from_env",
    # Enums
    "BridgeMode",
    "BrushType",
    "ExportFormat",
    "ImageFormat",
    "MapType",
    # Base models
    "ZBrushResponse",
    "Vector3",
    "Color",
    "StrokePoint",
    # Scene models
    "NewDocumentRequest",
    "LoadProjectRequest",
    "SaveProjectRequest",
    "DocumentSettingsRequest",
    "DocumentInfo",
    # Subtool models
    "SubtoolInfo",
    "ListSubtoolsRequest",
    "ListSubtoolsResponse",
    "SelectSubtoolRequest",
    "CreateSubtoolRequest",
    "DuplicateSubtoolRequest",
    "DeleteSubtoolRequest",
    "SubtoolVisibilityRequest",
    "RenameSubtoolRequest",
    # Transform models
    "TransformInfo",
    "GetTransformRequest",
    "SetTransformRequest",
    "MoveRequest",
    "RotateRequest",
    "ScaleRequest",
    # Sculpting models
    "SelectBrushRequest",
    "BrushSettingsRequest",
    "BrushSettings",
    "PerformStrokeRequest",
    "PerformStrokesRequest",
    # Mesh models
    "SubdivideRequest",
    "DecimateRequest",
    "MeshInfo",
    "GetMeshInfoRequest",
    "DynameshRequest",
    "ZRemesherRequest",
    # Masking models
    "MaskAllRequest",
    "ClearMaskRequest",
    "InvertMaskRequest",
    "MaskByFeatureRequest",
    "BlurMaskRequest",
    "SharpenMaskRequest",
    "GrowMaskRequest",
    "ShrinkMaskRequest",
    # Material models
    "ApplyMaterialRequest",
    "FillColorRequest",
    "GenerateMapRequest",
    "GenerateMapResponse",
    # Render models
    "RenderBPRRequest",
    "ExportViewportRequest",
    "ViewportImageResponse",
    "ExportMeshRequest",
    # Timeline models
    "TimelineInfo",
    "SetTimelineFrameRequest",
    "CreateKeyframeRequest",
    "DeleteKeyframeRequest",
    "RenderTurntableRequest",
    # Batch models
    "BatchDecimateRequest",
    "BatchExportRequest",
    "BatchOperationResult",
    "BatchSubdivideRequest",
    "BatchApplyMaterialRequest",
    # Connection models
    "ZBrushInfo",
    "ConnectionConfig",
    # Errors
    "BridgeError",
]
