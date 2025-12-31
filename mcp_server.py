"""ZBrush MCP Server - Model Context Protocol server for ZBrush control.

This MCP server provides AI agents with comprehensive control over ZBrush
through the Python SDK, enabling automated 3D modeling, sculpting, and
rendering workflows.

Environment Variables:
    ZBRUSH_BRIDGE_MODE: Communication mode (socket, file, batch)
    ZBRUSH_HOST: Host for socket mode (default: localhost)
    ZBRUSH_PORT: Port for socket mode (default: 9876)
    ZBRUSH_FILE_DIR: Directory for file-based communication
    ZBRUSH_TIMEOUT: Command timeout in seconds (default: 30)
    ZBRUSH_PATH: Path to ZBrush executable (for batch mode)
"""

import logging
import os
import tempfile
from contextlib import asynccontextmanager
from typing import Any, AsyncIterator, List, Literal, Optional

from mcp.server.fastmcp import Context, FastMCP, Image
from pydantic import BaseModel, Field

from src.zbrush_mcp import (
    ZBrushClient,
    # Models
    Color,
    Vector3,
    StrokePoint,
    # Scene
    NewDocumentRequest,
    LoadProjectRequest,
    SaveProjectRequest,
    DocumentSettingsRequest,
    # Subtool
    ListSubtoolsRequest,
    SelectSubtoolRequest,
    CreateSubtoolRequest,
    DuplicateSubtoolRequest,
    DeleteSubtoolRequest,
    SubtoolVisibilityRequest,
    RenameSubtoolRequest,
    # Transform
    GetTransformRequest,
    SetTransformRequest,
    MoveRequest,
    RotateRequest,
    ScaleRequest,
    # Sculpting
    SelectBrushRequest,
    BrushSettingsRequest,
    PerformStrokeRequest,
    PerformStrokesRequest,
    # Mesh
    SubdivideRequest,
    DecimateRequest,
    GetMeshInfoRequest,
    DynameshRequest,
    ZRemesherRequest,
    # Masking
    MaskAllRequest,
    ClearMaskRequest,
    InvertMaskRequest,
    MaskByFeatureRequest,
    BlurMaskRequest,
    SharpenMaskRequest,
    GrowMaskRequest,
    ShrinkMaskRequest,
    # Material
    ApplyMaterialRequest,
    FillColorRequest,
    GenerateMapRequest,
    MapType,
    # Render
    RenderBPRRequest,
    ExportViewportRequest,
    ExportMeshRequest,
    ImageFormat,
    ExportFormat,
    # Timeline
    SetTimelineFrameRequest,
    CreateKeyframeRequest,
    DeleteKeyframeRequest,
    RenderTurntableRequest,
    # Batch
    BatchDecimateRequest,
    BatchExportRequest,
    BatchSubdivideRequest,
    BatchApplyMaterialRequest,
)


# =============================================================================
# Logging Setup
# =============================================================================

def setup_mcp_logging():
    """Standard logging setup for MCP servers."""
    logger_name = os.getenv("LOGGER_NAME", "zbrush_mcp")
    logger_path = os.getenv("LOGGER_PATH")
    
    logger = logging.getLogger(logger_name)
    
    if logger_path and not logger.handlers:
        handler = logging.FileHandler(logger_path, mode='a')
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s'
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
    
    return logger


logger = setup_mcp_logging()


# =============================================================================
# MCP Request Models
# =============================================================================

# Scene Models
class ZBrushNewDocumentRequest(BaseModel):
    """Request to create a new ZBrush document."""
    width: int = Field(2048, ge=256, le=8192, description="Document width in pixels")
    height: int = Field(2048, ge=256, le=8192, description="Document height in pixels")
    clear_existing: bool = Field(True, description="Whether to clear existing content")


class ZBrushLoadProjectRequest(BaseModel):
    """Request to load a ZBrush project."""
    filepath: str = Field(..., description="Path to the ZBrush project file (.ZPR)")


class ZBrushSaveProjectRequest(BaseModel):
    """Request to save the current project."""
    filepath: Optional[str] = Field(None, description="Path to save to (None for current)")


# Subtool Models
class ZBrushListSubtoolsRequest(BaseModel):
    """Request to list subtools."""
    include_hidden: bool = Field(True, description="Include hidden subtools")
    include_poly_count: bool = Field(False, description="Include polygon counts")


class ZBrushSelectSubtoolRequest(BaseModel):
    """Request to select a subtool."""
    index: Optional[int] = Field(None, description="Subtool index to select")
    name: Optional[str] = Field(None, description="Subtool name to select")


class ZBrushCreateSubtoolRequest(BaseModel):
    """Request to create a new subtool."""
    primitive: Literal["sphere", "cube", "cylinder", "plane", "cone", "torus"] = Field(
        "sphere", description="Primitive type to create"
    )
    name: Optional[str] = Field(None, description="Name for the new subtool")


class ZBrushDuplicateSubtoolRequest(BaseModel):
    """Request to duplicate a subtool."""
    source_index: Optional[int] = Field(None, description="Index of subtool to duplicate")
    new_name: Optional[str] = Field(None, description="Name for the duplicate")


class ZBrushDeleteSubtoolRequest(BaseModel):
    """Request to delete a subtool."""
    index: Optional[int] = Field(None, description="Index of subtool to delete")


class ZBrushSubtoolVisibilityRequest(BaseModel):
    """Request to change subtool visibility."""
    index: Optional[int] = Field(None, description="Subtool index")
    visible: bool = Field(..., description="Whether to show or hide")


class ZBrushRenameSubtoolRequest(BaseModel):
    """Request to rename a subtool."""
    index: Optional[int] = Field(None, description="Subtool index")
    new_name: str = Field(..., description="New name for the subtool")


# Transform Models
class ZBrushVector3(BaseModel):
    """3D vector for positions, rotations, scales."""
    x: float = Field(0.0, description="X component")
    y: float = Field(0.0, description="Y component")
    z: float = Field(0.0, description="Z component")


class ZBrushGetTransformRequest(BaseModel):
    """Request to get transform of a subtool."""
    subtool_index: Optional[int] = Field(None, description="Subtool index (None=current)")


class ZBrushSetTransformRequest(BaseModel):
    """Request to set transform of a subtool."""
    subtool_index: Optional[int] = Field(None, description="Subtool index (None=current)")
    position: Optional[ZBrushVector3] = Field(None, description="New position")
    rotation: Optional[ZBrushVector3] = Field(None, description="New rotation in degrees")
    scale: Optional[ZBrushVector3] = Field(None, description="New scale")


class ZBrushMoveRequest(BaseModel):
    """Request to move a subtool."""
    subtool_index: Optional[int] = Field(None, description="Subtool index")
    offset_x: float = Field(0.0, description="X offset")
    offset_y: float = Field(0.0, description="Y offset")
    offset_z: float = Field(0.0, description="Z offset")


class ZBrushRotateRequest(BaseModel):
    """Request to rotate a subtool."""
    subtool_index: Optional[int] = Field(None, description="Subtool index")
    angle_x: float = Field(0.0, description="X rotation in degrees")
    angle_y: float = Field(0.0, description="Y rotation in degrees")
    angle_z: float = Field(0.0, description="Z rotation in degrees")


class ZBrushScaleRequest(BaseModel):
    """Request to scale a subtool."""
    subtool_index: Optional[int] = Field(None, description="Subtool index")
    factor_x: float = Field(1.0, description="X scale factor")
    factor_y: float = Field(1.0, description="Y scale factor")
    factor_z: float = Field(1.0, description="Z scale factor")
    uniform: bool = Field(False, description="Use X factor for all axes")


# Sculpting Models
class ZBrushSelectBrushRequest(BaseModel):
    """Request to select a sculpting brush."""
    brush_name: str = Field(..., description="Name of the brush to select")


class ZBrushBrushSettingsRequest(BaseModel):
    """Request to modify brush settings."""
    size: Optional[int] = Field(None, ge=1, le=500, description="Brush size")
    intensity: Optional[float] = Field(None, ge=0.0, le=1.0, description="Brush intensity")
    zadd: Optional[bool] = Field(None, description="Add mode")
    zsub: Optional[bool] = Field(None, description="Subtract mode")


class ZBrushStrokePoint(BaseModel):
    """A single point in a sculpting stroke."""
    x: float = Field(..., description="X canvas coordinate")
    y: float = Field(..., description="Y canvas coordinate")
    pressure: float = Field(1.0, ge=0.0, le=1.0, description="Pressure (0-1)")


class ZBrushPerformStrokeRequest(BaseModel):
    """Request to perform a sculpting stroke."""
    points: List[ZBrushStrokePoint] = Field(..., min_length=2, description="Stroke points")
    brush_name: Optional[str] = Field(None, description="Brush to use")
    brush_size: Optional[int] = Field(None, description="Override brush size")
    brush_intensity: Optional[float] = Field(None, description="Override intensity")


# Mesh Models
class ZBrushSubdivideRequest(BaseModel):
    """Request to subdivide mesh."""
    subtool_index: Optional[int] = Field(None, description="Subtool index")
    levels: int = Field(1, ge=1, le=5, description="Subdivision levels to add")
    smooth: bool = Field(True, description="Apply smoothing")


class ZBrushDecimateRequest(BaseModel):
    """Request to decimate mesh."""
    subtool_index: Optional[int] = Field(None, description="Subtool index")
    target_percentage: float = Field(50.0, ge=1.0, le=100.0, description="Target poly %")


class ZBrushGetMeshInfoRequest(BaseModel):
    """Request to get mesh information."""
    subtool_index: Optional[int] = Field(None, description="Subtool index")
    include_geometry_stats: bool = Field(True, description="Include area/volume")


class ZBrushDynameshRequest(BaseModel):
    """Request to apply Dynamesh."""
    subtool_index: Optional[int] = Field(None, description="Subtool index")
    resolution: int = Field(128, ge=8, le=2048, description="Dynamesh resolution")


class ZBrushZRemesherRequest(BaseModel):
    """Request to apply ZRemesher."""
    subtool_index: Optional[int] = Field(None, description="Subtool index")
    target_poly_count: int = Field(5000, ge=100, description="Target poly count (thousands)")
    adaptive: bool = Field(True, description="Use adaptive size")


# Masking Models
class ZBrushMaskAllRequest(BaseModel):
    """Request to mask entire mesh."""
    subtool_index: Optional[int] = Field(None, description="Subtool index")
    intensity: float = Field(1.0, ge=0.0, le=1.0, description="Mask intensity")


class ZBrushClearMaskRequest(BaseModel):
    """Request to clear mask."""
    subtool_index: Optional[int] = Field(None, description="Subtool index")


class ZBrushInvertMaskRequest(BaseModel):
    """Request to invert mask."""
    subtool_index: Optional[int] = Field(None, description="Subtool index")


class ZBrushMaskByFeatureRequest(BaseModel):
    """Request to mask by geometric feature."""
    subtool_index: Optional[int] = Field(None, description="Subtool index")
    feature: Literal["cavity", "peaks", "border", "polygroups"] = Field(
        ..., description="Feature type to mask"
    )
    intensity: float = Field(1.0, ge=0.0, le=1.0, description="Mask intensity")


class ZBrushBlurMaskRequest(BaseModel):
    """Request to blur mask."""
    subtool_index: Optional[int] = Field(None, description="Subtool index")
    iterations: int = Field(1, ge=1, le=100, description="Blur iterations")


# Material Models
class ZBrushApplyMaterialRequest(BaseModel):
    """Request to apply a material."""
    material_name: str = Field(..., description="Material name")
    subtool_index: Optional[int] = Field(None, description="Subtool index")


class ZBrushColor(BaseModel):
    """RGB color value."""
    r: float = Field(0.0, ge=0.0, le=1.0, description="Red (0-1)")
    g: float = Field(0.0, ge=0.0, le=1.0, description="Green (0-1)")
    b: float = Field(0.0, ge=0.0, le=1.0, description="Blue (0-1)")


class ZBrushFillColorRequest(BaseModel):
    """Request to fill with color."""
    color: ZBrushColor = Field(..., description="Color to fill")
    subtool_index: Optional[int] = Field(None, description="Subtool index")
    fill_mode: Literal["object", "mask", "visible"] = Field("object", description="Fill mode")


class ZBrushGenerateMapRequest(BaseModel):
    """Request to generate a texture map."""
    map_type: Literal["normal", "displacement", "ao", "cavity", "mask"] = Field(
        ..., description="Map type"
    )
    subtool_index: Optional[int] = Field(None, description="Subtool index")
    resolution: int = Field(2048, ge=256, le=8192, description="Map resolution")
    filepath: Optional[str] = Field(None, description="Path to save map")


# Render Models
class ZBrushRenderBPRRequest(BaseModel):
    """Request to perform BPR render."""
    subsample: int = Field(1, ge=1, le=8, description="Antialiasing level")
    shadows: bool = Field(True, description="Enable shadows")
    ao: bool = Field(True, description="Enable ambient occlusion")


class ZBrushExportViewportRequest(BaseModel):
    """Request to export viewport image."""
    filepath: str = Field(..., description="Path to save the image")
    format: Literal["png", "psd", "jpg", "bmp", "tif"] = Field("png", description="Image format")
    render_bpr: bool = Field(False, description="Perform BPR render first")


class ZBrushCaptureViewportRequest(BaseModel):
    """Request to capture viewport for vision models."""
    max_size: int = Field(800, ge=100, le=4096, description="Max image dimension")
    render_bpr: bool = Field(False, description="Perform BPR render first")


class ZBrushExportMeshRequest(BaseModel):
    """Request to export mesh."""
    filepath: str = Field(..., description="Path to save the mesh")
    format: Literal["obj", "fbx", "stl", "ply", "ma", "goz"] = Field("obj", description="Format")
    subtool_index: Optional[int] = Field(None, description="Subtool to export")
    export_all: bool = Field(False, description="Export all subtools")


# Timeline Models
class ZBrushSetFrameRequest(BaseModel):
    """Request to set timeline frame."""
    frame: int = Field(..., ge=0, description="Frame number")


class ZBrushCreateKeyframeRequest(BaseModel):
    """Request to create keyframe."""
    frame: Optional[int] = Field(None, description="Frame number")
    subtool_index: Optional[int] = Field(None, description="Subtool index")


class ZBrushRenderTurntableRequest(BaseModel):
    """Request to render turntable animation."""
    output_dir: str = Field(..., description="Output directory")
    frames: int = Field(36, ge=4, le=360, description="Number of frames")
    format: Literal["png", "jpg"] = Field("png", description="Image format")
    render_bpr: bool = Field(True, description="Use BPR render")


# Batch Models
class ZBrushBatchDecimateRequest(BaseModel):
    """Request to decimate multiple subtools."""
    subtool_indices: Optional[List[int]] = Field(None, description="Indices to process")
    target_percentage: float = Field(50.0, ge=1.0, le=100.0, description="Target poly %")
    skip_hidden: bool = Field(True, description="Skip hidden subtools")


class ZBrushBatchExportRequest(BaseModel):
    """Request to export multiple subtools."""
    output_dir: str = Field(..., description="Output directory")
    format: Literal["obj", "fbx", "stl", "ply"] = Field("obj", description="Format")
    subtool_indices: Optional[List[int]] = Field(None, description="Indices to export")
    skip_hidden: bool = Field(True, description="Skip hidden subtools")


class ZBrushBatchSubdivideRequest(BaseModel):
    """Request to subdivide multiple subtools."""
    subtool_indices: Optional[List[int]] = Field(None, description="Indices to process")
    levels: int = Field(1, ge=1, le=3, description="Subdivision levels")
    skip_hidden: bool = Field(True, description="Skip hidden subtools")


class ZBrushBatchApplyMaterialRequest(BaseModel):
    """Request to apply material to multiple subtools."""
    material_name: str = Field(..., description="Material to apply")
    subtool_indices: Optional[List[int]] = Field(None, description="Indices to process")
    skip_hidden: bool = Field(True, description="Skip hidden subtools")


# =============================================================================
# MCP Context
# =============================================================================

class MCPContext:
    """Context holding the ZBrush client."""
    def __init__(self, client: ZBrushClient):
        self.client = client


@asynccontextmanager
async def lifespan(server: FastMCP) -> AsyncIterator[MCPContext]:
    """Manage ZBrush client lifecycle."""
    client = ZBrushClient()
    logger.info(f"ZBrush MCP server starting with bridge mode: {client.config.bridge_mode}")
    
    try:
        await client.connect()
        logger.info("Connected to ZBrush")
        yield MCPContext(client=client)
    except Exception as e:
        logger.error(f"Failed to connect to ZBrush: {e}")
        # Yield anyway so tools can provide helpful error messages
        yield MCPContext(client=client)
    finally:
        await client.disconnect()
        logger.info("Disconnected from ZBrush")


# =============================================================================
# MCP Server
# =============================================================================

mcp = FastMCP("ZBrush", lifespan=lifespan)


# =============================================================================
# Scene/Project Tools
# =============================================================================

@mcp.tool()
async def zbrush_get_info(ctx: Context) -> dict:
    """Get information about the connected ZBrush instance.
    
    Returns version, platform, and connection status.
    """
    client = ctx.request_context.lifespan_context.client
    try:
        info = await client.get_info()
        return {
            "version": info.version,
            "platform": info.platform,
            "memory_used_mb": info.memory_used,
            "is_connected": info.is_connected,
        }
    except Exception as e:
        logger.error(f"Failed to get ZBrush info: {e}")
        return {"error": str(e), "is_connected": False}


@mcp.tool()
async def zbrush_new_document(request: ZBrushNewDocumentRequest, ctx: Context) -> dict:
    """Create a new ZBrush document with specified dimensions."""
    client = ctx.request_context.lifespan_context.client
    try:
        result = await client.scene.new_document(NewDocumentRequest(
            width=request.width,
            height=request.height,
            clear_existing=request.clear_existing,
        ))
        return {"success": result.success, "message": result.message}
    except Exception as e:
        logger.error(f"Failed to create document: {e}")
        return {"success": False, "error": str(e)}


@mcp.tool()
async def zbrush_load_project(request: ZBrushLoadProjectRequest, ctx: Context) -> dict:
    """Load a ZBrush project file (.ZPR)."""
    client = ctx.request_context.lifespan_context.client
    try:
        result = await client.scene.load_project(LoadProjectRequest(
            filepath=request.filepath,
        ))
        return {"success": result.success, "message": result.message}
    except Exception as e:
        logger.error(f"Failed to load project: {e}")
        return {"success": False, "error": str(e)}


@mcp.tool()
async def zbrush_save_project(request: ZBrushSaveProjectRequest, ctx: Context) -> dict:
    """Save the current ZBrush project."""
    client = ctx.request_context.lifespan_context.client
    try:
        result = await client.scene.save_project(SaveProjectRequest(
            filepath=request.filepath,
        ))
        return {"success": result.success, "message": result.message}
    except Exception as e:
        logger.error(f"Failed to save project: {e}")
        return {"success": False, "error": str(e)}


@mcp.tool()
async def zbrush_get_document_info(ctx: Context) -> dict:
    """Get information about the current document."""
    client = ctx.request_context.lifespan_context.client
    try:
        info = await client.scene.get_document_info()
        return {
            "width": info.width,
            "height": info.height,
            "filepath": info.filepath,
            "modified": info.modified,
        }
    except Exception as e:
        logger.error(f"Failed to get document info: {e}")
        return {"error": str(e)}


# =============================================================================
# Subtool Tools
# =============================================================================

@mcp.tool()
async def zbrush_list_subtools(request: ZBrushListSubtoolsRequest, ctx: Context) -> dict:
    """List all subtools in the current tool.
    
    Returns subtool names, indices, visibility, and optionally polygon counts.
    """
    client = ctx.request_context.lifespan_context.client
    try:
        result = await client.subtool.list_subtools(ListSubtoolsRequest(
            include_hidden=request.include_hidden,
            include_poly_count=request.include_poly_count,
        ))
        return {
            "subtools": [
                {
                    "index": st.index,
                    "name": st.name,
                    "visible": st.visible,
                    "poly_count": st.poly_count,
                }
                for st in result.subtools
            ],
            "active_index": result.active_index,
            "total_count": result.total_count,
        }
    except Exception as e:
        logger.error(f"Failed to list subtools: {e}")
        return {"error": str(e)}


@mcp.tool()
async def zbrush_select_subtool(request: ZBrushSelectSubtoolRequest, ctx: Context) -> dict:
    """Select a subtool by index or name."""
    client = ctx.request_context.lifespan_context.client
    try:
        result = await client.subtool.select_subtool(SelectSubtoolRequest(
            index=request.index,
            name=request.name,
        ))
        return {"success": result.success, "message": result.message}
    except Exception as e:
        logger.error(f"Failed to select subtool: {e}")
        return {"success": False, "error": str(e)}


@mcp.tool()
async def zbrush_create_subtool(request: ZBrushCreateSubtoolRequest, ctx: Context) -> dict:
    """Create a new subtool from a primitive shape."""
    client = ctx.request_context.lifespan_context.client
    try:
        result = await client.subtool.create_subtool(CreateSubtoolRequest(
            primitive=request.primitive,
            name=request.name,
        ))
        return {"success": result.success, "message": result.message, "data": result.data}
    except Exception as e:
        logger.error(f"Failed to create subtool: {e}")
        return {"success": False, "error": str(e)}


@mcp.tool()
async def zbrush_duplicate_subtool(request: ZBrushDuplicateSubtoolRequest, ctx: Context) -> dict:
    """Duplicate an existing subtool."""
    client = ctx.request_context.lifespan_context.client
    try:
        result = await client.subtool.duplicate_subtool(DuplicateSubtoolRequest(
            source_index=request.source_index,
            new_name=request.new_name,
        ))
        return {"success": result.success, "message": result.message}
    except Exception as e:
        logger.error(f"Failed to duplicate subtool: {e}")
        return {"success": False, "error": str(e)}


@mcp.tool()
async def zbrush_delete_subtool(request: ZBrushDeleteSubtoolRequest, ctx: Context) -> dict:
    """Delete a subtool."""
    client = ctx.request_context.lifespan_context.client
    try:
        result = await client.subtool.delete_subtool(DeleteSubtoolRequest(
            index=request.index,
        ))
        return {"success": result.success, "message": result.message}
    except Exception as e:
        logger.error(f"Failed to delete subtool: {e}")
        return {"success": False, "error": str(e)}


@mcp.tool()
async def zbrush_set_subtool_visibility(request: ZBrushSubtoolVisibilityRequest, ctx: Context) -> dict:
    """Show or hide a subtool."""
    client = ctx.request_context.lifespan_context.client
    try:
        result = await client.subtool.set_visibility(SubtoolVisibilityRequest(
            index=request.index,
            visible=request.visible,
        ))
        return {"success": result.success, "message": result.message}
    except Exception as e:
        logger.error(f"Failed to set visibility: {e}")
        return {"success": False, "error": str(e)}


@mcp.tool()
async def zbrush_rename_subtool(request: ZBrushRenameSubtoolRequest, ctx: Context) -> dict:
    """Rename a subtool."""
    client = ctx.request_context.lifespan_context.client
    try:
        result = await client.subtool.rename_subtool(RenameSubtoolRequest(
            index=request.index,
            new_name=request.new_name,
        ))
        return {"success": result.success, "message": result.message}
    except Exception as e:
        logger.error(f"Failed to rename subtool: {e}")
        return {"success": False, "error": str(e)}


# =============================================================================
# Transform Tools
# =============================================================================

@mcp.tool()
async def zbrush_get_transform(request: ZBrushGetTransformRequest, ctx: Context) -> dict:
    """Get the current transform (position, rotation, scale) of a subtool."""
    client = ctx.request_context.lifespan_context.client
    try:
        result = await client.transform.get_transform(GetTransformRequest(
            subtool_index=request.subtool_index,
        ))
        return {
            "position": {"x": result.position.x, "y": result.position.y, "z": result.position.z},
            "rotation": {"x": result.rotation.x, "y": result.rotation.y, "z": result.rotation.z},
            "scale": {"x": result.scale.x, "y": result.scale.y, "z": result.scale.z},
        }
    except Exception as e:
        logger.error(f"Failed to get transform: {e}")
        return {"error": str(e)}


@mcp.tool()
async def zbrush_set_transform(request: ZBrushSetTransformRequest, ctx: Context) -> dict:
    """Set the transform (position, rotation, scale) of a subtool."""
    client = ctx.request_context.lifespan_context.client
    try:
        position = Vector3(x=request.position.x, y=request.position.y, z=request.position.z) if request.position else None
        rotation = Vector3(x=request.rotation.x, y=request.rotation.y, z=request.rotation.z) if request.rotation else None
        scale = Vector3(x=request.scale.x, y=request.scale.y, z=request.scale.z) if request.scale else None
        
        result = await client.transform.set_transform(SetTransformRequest(
            subtool_index=request.subtool_index,
            position=position,
            rotation=rotation,
            scale=scale,
        ))
        return {"success": result.success, "message": result.message}
    except Exception as e:
        logger.error(f"Failed to set transform: {e}")
        return {"success": False, "error": str(e)}


@mcp.tool()
async def zbrush_move(request: ZBrushMoveRequest, ctx: Context) -> dict:
    """Move a subtool by an offset."""
    client = ctx.request_context.lifespan_context.client
    try:
        result = await client.transform.move(MoveRequest(
            subtool_index=request.subtool_index,
            offset=Vector3(x=request.offset_x, y=request.offset_y, z=request.offset_z),
        ))
        return {"success": result.success, "message": result.message}
    except Exception as e:
        logger.error(f"Failed to move: {e}")
        return {"success": False, "error": str(e)}


@mcp.tool()
async def zbrush_rotate(request: ZBrushRotateRequest, ctx: Context) -> dict:
    """Rotate a subtool by specified angles."""
    client = ctx.request_context.lifespan_context.client
    try:
        result = await client.transform.rotate(RotateRequest(
            subtool_index=request.subtool_index,
            angles=Vector3(x=request.angle_x, y=request.angle_y, z=request.angle_z),
        ))
        return {"success": result.success, "message": result.message}
    except Exception as e:
        logger.error(f"Failed to rotate: {e}")
        return {"success": False, "error": str(e)}


@mcp.tool()
async def zbrush_scale(request: ZBrushScaleRequest, ctx: Context) -> dict:
    """Scale a subtool by specified factors."""
    client = ctx.request_context.lifespan_context.client
    try:
        result = await client.transform.scale(ScaleRequest(
            subtool_index=request.subtool_index,
            factors=Vector3(x=request.factor_x, y=request.factor_y, z=request.factor_z),
            uniform=request.uniform,
        ))
        return {"success": result.success, "message": result.message}
    except Exception as e:
        logger.error(f"Failed to scale: {e}")
        return {"success": False, "error": str(e)}


# =============================================================================
# Sculpting Tools
# =============================================================================

@mcp.tool()
async def zbrush_select_brush(request: ZBrushSelectBrushRequest, ctx: Context) -> dict:
    """Select a sculpting brush by name.
    
    Common brushes: Standard, Clay, ClayBuildup, Move, Smooth, Inflate, 
    Pinch, Flatten, DamStandard, SnakeHook, Mask, ZModeler
    """
    client = ctx.request_context.lifespan_context.client
    try:
        result = await client.sculpting.select_brush(SelectBrushRequest(
            brush_name=request.brush_name,
        ))
        return {"success": result.success, "message": result.message}
    except Exception as e:
        logger.error(f"Failed to select brush: {e}")
        return {"success": False, "error": str(e)}


@mcp.tool()
async def zbrush_get_brush_settings(ctx: Context) -> dict:
    """Get current brush settings."""
    client = ctx.request_context.lifespan_context.client
    try:
        settings = await client.sculpting.get_brush_settings()
        return {
            "name": settings.name,
            "size": settings.size,
            "intensity": settings.intensity,
            "focal_shift": settings.focal_shift,
            "zadd": settings.zadd,
            "zsub": settings.zsub,
            "rgb": settings.rgb,
        }
    except Exception as e:
        logger.error(f"Failed to get brush settings: {e}")
        return {"error": str(e)}


@mcp.tool()
async def zbrush_set_brush_settings(request: ZBrushBrushSettingsRequest, ctx: Context) -> dict:
    """Modify brush settings (size, intensity, zadd/zsub mode)."""
    client = ctx.request_context.lifespan_context.client
    try:
        result = await client.sculpting.set_brush_settings(BrushSettingsRequest(
            size=request.size,
            intensity=request.intensity,
            zadd=request.zadd,
            zsub=request.zsub,
        ))
        return {"success": result.success, "message": result.message}
    except Exception as e:
        logger.error(f"Failed to set brush settings: {e}")
        return {"success": False, "error": str(e)}


@mcp.tool()
async def zbrush_perform_stroke(request: ZBrushPerformStrokeRequest, ctx: Context) -> dict:
    """Perform a sculpting stroke on the canvas.
    
    Provide a list of points with x, y coordinates and optional pressure.
    """
    client = ctx.request_context.lifespan_context.client
    try:
        points = [StrokePoint(x=p.x, y=p.y, pressure=p.pressure) for p in request.points]
        result = await client.sculpting.perform_stroke(PerformStrokeRequest(
            points=points,
            brush_name=request.brush_name,
            brush_size=request.brush_size,
            brush_intensity=request.brush_intensity,
        ))
        return {"success": result.success, "message": result.message}
    except Exception as e:
        logger.error(f"Failed to perform stroke: {e}")
        return {"success": False, "error": str(e)}


@mcp.tool()
async def zbrush_list_brushes(ctx: Context) -> dict:
    """List available sculpting brushes."""
    client = ctx.request_context.lifespan_context.client
    try:
        brushes = await client.sculpting.list_brushes()
        return {"brushes": brushes}
    except Exception as e:
        logger.error(f"Failed to list brushes: {e}")
        return {"error": str(e)}


@mcp.tool()
async def zbrush_enable_symmetry(axis: str, ctx: Context) -> dict:
    """Enable symmetry on specified axis (x, y, or z)."""
    client = ctx.request_context.lifespan_context.client
    try:
        result = await client.sculpting.enable_symmetry(axis)
        return {"success": result.success, "message": result.message}
    except Exception as e:
        logger.error(f"Failed to enable symmetry: {e}")
        return {"success": False, "error": str(e)}


@mcp.tool()
async def zbrush_disable_symmetry(ctx: Context) -> dict:
    """Disable symmetry."""
    client = ctx.request_context.lifespan_context.client
    try:
        result = await client.sculpting.disable_symmetry()
        return {"success": result.success, "message": result.message}
    except Exception as e:
        logger.error(f"Failed to disable symmetry: {e}")
        return {"success": False, "error": str(e)}


# =============================================================================
# Mesh Tools
# =============================================================================

@mcp.tool()
async def zbrush_get_mesh_info(request: ZBrushGetMeshInfoRequest, ctx: Context) -> dict:
    """Get detailed information about mesh geometry.
    
    Returns polygon count, vertex count, subdivision levels, and geometry stats.
    """
    client = ctx.request_context.lifespan_context.client
    try:
        info = await client.mesh.get_mesh_info(GetMeshInfoRequest(
            subtool_index=request.subtool_index,
            include_geometry_stats=request.include_geometry_stats,
        ))
        return {
            "poly_count": info.poly_count,
            "vertex_count": info.vertex_count,
            "subdivision_level": info.subdivision_level,
            "max_subdivision_level": info.max_subdivision_level,
            "is_polymesh": info.is_polymesh,
            "is_watertight": info.is_watertight,
            "surface_area": info.surface_area,
            "volume": info.volume,
        }
    except Exception as e:
        logger.error(f"Failed to get mesh info: {e}")
        return {"error": str(e)}


@mcp.tool()
async def zbrush_subdivide(request: ZBrushSubdivideRequest, ctx: Context) -> dict:
    """Subdivide the mesh to add detail."""
    client = ctx.request_context.lifespan_context.client
    try:
        result = await client.mesh.subdivide(SubdivideRequest(
            subtool_index=request.subtool_index,
            levels=request.levels,
            smooth=request.smooth,
        ))
        return {"success": result.success, "message": result.message}
    except Exception as e:
        logger.error(f"Failed to subdivide: {e}")
        return {"success": False, "error": str(e)}


@mcp.tool()
async def zbrush_decimate(request: ZBrushDecimateRequest, ctx: Context) -> dict:
    """Reduce polygon count while preserving detail."""
    client = ctx.request_context.lifespan_context.client
    try:
        result = await client.mesh.decimate(DecimateRequest(
            subtool_index=request.subtool_index,
            target_percentage=request.target_percentage,
        ))
        return {"success": result.success, "message": result.message}
    except Exception as e:
        logger.error(f"Failed to decimate: {e}")
        return {"success": False, "error": str(e)}


@mcp.tool()
async def zbrush_dynamesh(request: ZBrushDynameshRequest, ctx: Context) -> dict:
    """Apply Dynamesh to create uniform topology."""
    client = ctx.request_context.lifespan_context.client
    try:
        result = await client.mesh.dynamesh(DynameshRequest(
            subtool_index=request.subtool_index,
            resolution=request.resolution,
        ))
        return {"success": result.success, "message": result.message}
    except Exception as e:
        logger.error(f"Failed to apply dynamesh: {e}")
        return {"success": False, "error": str(e)}


@mcp.tool()
async def zbrush_zremesher(request: ZBrushZRemesherRequest, ctx: Context) -> dict:
    """Apply ZRemesher for clean quad topology."""
    client = ctx.request_context.lifespan_context.client
    try:
        result = await client.mesh.zremesher(ZRemesherRequest(
            subtool_index=request.subtool_index,
            target_poly_count=request.target_poly_count,
            adaptive=request.adaptive,
        ))
        return {"success": result.success, "message": result.message}
    except Exception as e:
        logger.error(f"Failed to apply zremesher: {e}")
        return {"success": False, "error": str(e)}


@mcp.tool()
async def zbrush_mirror(axis: str, merge: bool, ctx: Context) -> dict:
    """Mirror the mesh on specified axis."""
    client = ctx.request_context.lifespan_context.client
    try:
        result = await client.mesh.mirror(axis=axis, merge=merge)
        return {"success": result.success, "message": result.message}
    except Exception as e:
        logger.error(f"Failed to mirror: {e}")
        return {"success": False, "error": str(e)}


@mcp.tool()
async def zbrush_close_holes(ctx: Context) -> dict:
    """Close holes in the mesh to make it watertight."""
    client = ctx.request_context.lifespan_context.client
    try:
        result = await client.mesh.close_holes()
        return {"success": result.success, "message": result.message}
    except Exception as e:
        logger.error(f"Failed to close holes: {e}")
        return {"success": False, "error": str(e)}


# =============================================================================
# Masking Tools
# =============================================================================

@mcp.tool()
async def zbrush_mask_all(request: ZBrushMaskAllRequest, ctx: Context) -> dict:
    """Mask the entire mesh."""
    client = ctx.request_context.lifespan_context.client
    try:
        result = await client.masking.mask_all(MaskAllRequest(
            subtool_index=request.subtool_index,
            intensity=request.intensity,
        ))
        return {"success": result.success, "message": result.message}
    except Exception as e:
        logger.error(f"Failed to mask all: {e}")
        return {"success": False, "error": str(e)}


@mcp.tool()
async def zbrush_clear_mask(request: ZBrushClearMaskRequest, ctx: Context) -> dict:
    """Clear all masking from the mesh."""
    client = ctx.request_context.lifespan_context.client
    try:
        result = await client.masking.clear_mask(ClearMaskRequest(
            subtool_index=request.subtool_index,
        ))
        return {"success": result.success, "message": result.message}
    except Exception as e:
        logger.error(f"Failed to clear mask: {e}")
        return {"success": False, "error": str(e)}


@mcp.tool()
async def zbrush_invert_mask(request: ZBrushInvertMaskRequest, ctx: Context) -> dict:
    """Invert the current mask."""
    client = ctx.request_context.lifespan_context.client
    try:
        result = await client.masking.invert_mask(InvertMaskRequest(
            subtool_index=request.subtool_index,
        ))
        return {"success": result.success, "message": result.message}
    except Exception as e:
        logger.error(f"Failed to invert mask: {e}")
        return {"success": False, "error": str(e)}


@mcp.tool()
async def zbrush_mask_by_feature(request: ZBrushMaskByFeatureRequest, ctx: Context) -> dict:
    """Mask by geometric feature (cavity, peaks, border, polygroups)."""
    client = ctx.request_context.lifespan_context.client
    try:
        result = await client.masking.mask_by_feature(MaskByFeatureRequest(
            subtool_index=request.subtool_index,
            feature=request.feature,
            intensity=request.intensity,
        ))
        return {"success": result.success, "message": result.message}
    except Exception as e:
        logger.error(f"Failed to mask by feature: {e}")
        return {"success": False, "error": str(e)}


@mcp.tool()
async def zbrush_blur_mask(request: ZBrushBlurMaskRequest, ctx: Context) -> dict:
    """Blur/soften the mask edges."""
    client = ctx.request_context.lifespan_context.client
    try:
        result = await client.masking.blur_mask(BlurMaskRequest(
            subtool_index=request.subtool_index,
            iterations=request.iterations,
        ))
        return {"success": result.success, "message": result.message}
    except Exception as e:
        logger.error(f"Failed to blur mask: {e}")
        return {"success": False, "error": str(e)}


# =============================================================================
# Material Tools
# =============================================================================

@mcp.tool()
async def zbrush_apply_material(request: ZBrushApplyMaterialRequest, ctx: Context) -> dict:
    """Apply a material to a subtool."""
    client = ctx.request_context.lifespan_context.client
    try:
        result = await client.material.apply_material(ApplyMaterialRequest(
            material_name=request.material_name,
            subtool_index=request.subtool_index,
        ))
        return {"success": result.success, "message": result.message}
    except Exception as e:
        logger.error(f"Failed to apply material: {e}")
        return {"success": False, "error": str(e)}


@mcp.tool()
async def zbrush_fill_color(request: ZBrushFillColorRequest, ctx: Context) -> dict:
    """Fill subtool with polypaint color."""
    client = ctx.request_context.lifespan_context.client
    try:
        result = await client.material.fill_color(FillColorRequest(
            color=Color(r=request.color.r, g=request.color.g, b=request.color.b),
            subtool_index=request.subtool_index,
            fill_mode=request.fill_mode,
        ))
        return {"success": result.success, "message": result.message}
    except Exception as e:
        logger.error(f"Failed to fill color: {e}")
        return {"success": False, "error": str(e)}


@mcp.tool()
async def zbrush_generate_map(request: ZBrushGenerateMapRequest, ctx: Context) -> dict:
    """Generate a texture map (normal, displacement, AO, cavity, mask)."""
    client = ctx.request_context.lifespan_context.client
    try:
        map_type_map = {
            "normal": MapType.NORMAL,
            "displacement": MapType.DISPLACEMENT,
            "ao": MapType.AO,
            "cavity": MapType.CAVITY,
            "mask": MapType.MASK,
        }
        result = await client.material.generate_map(GenerateMapRequest(
            map_type=map_type_map[request.map_type],
            subtool_index=request.subtool_index,
            resolution=request.resolution,
            filepath=request.filepath,
        ))
        return {
            "success": result.success,
            "map_type": result.map_type.value,
            "filepath": result.filepath,
            "resolution": result.resolution,
        }
    except Exception as e:
        logger.error(f"Failed to generate map: {e}")
        return {"success": False, "error": str(e)}


@mcp.tool()
async def zbrush_list_materials(ctx: Context) -> dict:
    """List available materials."""
    client = ctx.request_context.lifespan_context.client
    try:
        materials = await client.material.list_materials()
        return {"materials": materials}
    except Exception as e:
        logger.error(f"Failed to list materials: {e}")
        return {"error": str(e)}


# =============================================================================
# Render/Export Tools
# =============================================================================

@mcp.tool()
async def zbrush_render_bpr(request: ZBrushRenderBPRRequest, ctx: Context) -> dict:
    """Perform Best Preview Render (BPR)."""
    client = ctx.request_context.lifespan_context.client
    try:
        result = await client.render.render_bpr(RenderBPRRequest(
            subsample=request.subsample,
            shadows=request.shadows,
            ao=request.ao,
        ))
        return {"success": result.success, "message": result.message}
    except Exception as e:
        logger.error(f"Failed to render BPR: {e}")
        return {"success": False, "error": str(e)}


@mcp.tool()
async def zbrush_export_viewport(request: ZBrushExportViewportRequest, ctx: Context) -> dict:
    """Export the viewport as an image file."""
    client = ctx.request_context.lifespan_context.client
    try:
        format_map = {
            "png": ImageFormat.PNG,
            "psd": ImageFormat.PSD,
            "jpg": ImageFormat.JPG,
            "bmp": ImageFormat.BMP,
            "tif": ImageFormat.TIF,
        }
        result = await client.render.export_viewport(ExportViewportRequest(
            filepath=request.filepath,
            format=format_map[request.format],
            render_bpr=request.render_bpr,
        ))
        return {
            "success": result.success,
            "width": result.width,
            "height": result.height,
            "filepath": result.filepath,
        }
    except Exception as e:
        logger.error(f"Failed to export viewport: {e}")
        return {"success": False, "error": str(e)}


@mcp.tool()
async def zbrush_see_viewport(request: ZBrushCaptureViewportRequest, ctx: Context) -> Image:
    """Capture the current ZBrush viewport for visual feedback.
    
    Returns an image that can be viewed by multimodal AI models to understand
    the current state of the 3D model and provide feedback.
    
    Use this tool to:
    - Check the result of sculpting operations
    - Verify mesh changes
    - Get visual feedback before making decisions
    """
    client = ctx.request_context.lifespan_context.client
    try:
        # Optionally render BPR first for higher quality
        if request.render_bpr:
            await client.render.render_bpr(RenderBPRRequest())
        
        # Capture viewport as bytes
        image_bytes = await client.render.capture_viewport(max_size=request.max_size)
        
        return Image(data=image_bytes, format="png")
    except Exception as e:
        logger.error(f"Failed to capture viewport: {e}")
        raise RuntimeError(f"Failed to capture viewport: {e}")


@mcp.tool()
async def zbrush_export_mesh(request: ZBrushExportMeshRequest, ctx: Context) -> dict:
    """Export mesh to file (OBJ, FBX, STL, etc.)."""
    client = ctx.request_context.lifespan_context.client
    try:
        format_map = {
            "obj": ExportFormat.OBJ,
            "fbx": ExportFormat.FBX,
            "stl": ExportFormat.STL,
            "ply": ExportFormat.PLY,
            "ma": ExportFormat.MA,
            "goz": ExportFormat.GOZ,
        }
        result = await client.render.export_mesh(ExportMeshRequest(
            filepath=request.filepath,
            format=format_map[request.format],
            subtool_index=request.subtool_index,
            export_all=request.export_all,
        ))
        return {"success": result.success, "message": result.message}
    except Exception as e:
        logger.error(f"Failed to export mesh: {e}")
        return {"success": False, "error": str(e)}


# =============================================================================
# Timeline Tools
# =============================================================================

@mcp.tool()
async def zbrush_get_timeline_info(ctx: Context) -> dict:
    """Get timeline information."""
    client = ctx.request_context.lifespan_context.client
    try:
        info = await client.timeline.get_timeline_info()
        return {
            "current_frame": info.current_frame,
            "total_frames": info.total_frames,
            "keyframe_count": info.keyframe_count,
            "fps": info.fps,
        }
    except Exception as e:
        logger.error(f"Failed to get timeline info: {e}")
        return {"error": str(e)}


@mcp.tool()
async def zbrush_set_frame(request: ZBrushSetFrameRequest, ctx: Context) -> dict:
    """Set the current timeline frame."""
    client = ctx.request_context.lifespan_context.client
    try:
        result = await client.timeline.set_frame(SetTimelineFrameRequest(
            frame=request.frame,
        ))
        return {"success": result.success, "message": result.message}
    except Exception as e:
        logger.error(f"Failed to set frame: {e}")
        return {"success": False, "error": str(e)}


@mcp.tool()
async def zbrush_create_keyframe(request: ZBrushCreateKeyframeRequest, ctx: Context) -> dict:
    """Create a keyframe at the current or specified frame."""
    client = ctx.request_context.lifespan_context.client
    try:
        result = await client.timeline.create_keyframe(CreateKeyframeRequest(
            frame=request.frame,
            subtool_index=request.subtool_index,
        ))
        return {"success": result.success, "message": result.message}
    except Exception as e:
        logger.error(f"Failed to create keyframe: {e}")
        return {"success": False, "error": str(e)}


@mcp.tool()
async def zbrush_render_turntable(request: ZBrushRenderTurntableRequest, ctx: Context) -> dict:
    """Render a turntable animation sequence."""
    client = ctx.request_context.lifespan_context.client
    try:
        format_map = {"png": ImageFormat.PNG, "jpg": ImageFormat.JPG}
        result = await client.timeline.render_turntable(RenderTurntableRequest(
            output_dir=request.output_dir,
            frames=request.frames,
            format=format_map[request.format],
            render_bpr=request.render_bpr,
        ))
        return {"success": result.success, "message": result.message, "data": result.data}
    except Exception as e:
        logger.error(f"Failed to render turntable: {e}")
        return {"success": False, "error": str(e)}


# =============================================================================
# Batch Tools
# =============================================================================

@mcp.tool()
async def zbrush_batch_decimate(request: ZBrushBatchDecimateRequest, ctx: Context) -> dict:
    """Decimate multiple subtools at once."""
    client = ctx.request_context.lifespan_context.client
    try:
        result = await client.batch.batch_decimate(BatchDecimateRequest(
            subtool_indices=request.subtool_indices,
            target_percentage=request.target_percentage,
            skip_hidden=request.skip_hidden,
        ))
        return {
            "total": result.total,
            "succeeded": result.succeeded,
            "failed": result.failed,
            "results": result.results,
        }
    except Exception as e:
        logger.error(f"Failed to batch decimate: {e}")
        return {"error": str(e)}


@mcp.tool()
async def zbrush_batch_export(request: ZBrushBatchExportRequest, ctx: Context) -> dict:
    """Export multiple subtools at once."""
    client = ctx.request_context.lifespan_context.client
    try:
        format_map = {
            "obj": ExportFormat.OBJ,
            "fbx": ExportFormat.FBX,
            "stl": ExportFormat.STL,
            "ply": ExportFormat.PLY,
        }
        result = await client.batch.batch_export(BatchExportRequest(
            output_dir=request.output_dir,
            format=format_map[request.format],
            subtool_indices=request.subtool_indices,
            skip_hidden=request.skip_hidden,
        ))
        return {
            "total": result.total,
            "succeeded": result.succeeded,
            "failed": result.failed,
            "results": result.results,
        }
    except Exception as e:
        logger.error(f"Failed to batch export: {e}")
        return {"error": str(e)}


@mcp.tool()
async def zbrush_batch_subdivide(request: ZBrushBatchSubdivideRequest, ctx: Context) -> dict:
    """Subdivide multiple subtools at once."""
    client = ctx.request_context.lifespan_context.client
    try:
        result = await client.batch.batch_subdivide(BatchSubdivideRequest(
            subtool_indices=request.subtool_indices,
            levels=request.levels,
            skip_hidden=request.skip_hidden,
        ))
        return {
            "total": result.total,
            "succeeded": result.succeeded,
            "failed": result.failed,
            "results": result.results,
        }
    except Exception as e:
        logger.error(f"Failed to batch subdivide: {e}")
        return {"error": str(e)}


@mcp.tool()
async def zbrush_batch_apply_material(request: ZBrushBatchApplyMaterialRequest, ctx: Context) -> dict:
    """Apply material to multiple subtools at once."""
    client = ctx.request_context.lifespan_context.client
    try:
        result = await client.batch.batch_apply_material(BatchApplyMaterialRequest(
            material_name=request.material_name,
            subtool_indices=request.subtool_indices,
            skip_hidden=request.skip_hidden,
        ))
        return {
            "total": result.total,
            "succeeded": result.succeeded,
            "failed": result.failed,
            "results": result.results,
        }
    except Exception as e:
        logger.error(f"Failed to batch apply material: {e}")
        return {"error": str(e)}


# =============================================================================
# Low-Level Tools
# =============================================================================

@mcp.tool()
async def zbrush_press_button(ui_path: str, ctx: Context) -> dict:
    """Press a ZBrush UI button/command directly.
    
    This is a low-level tool for advanced users. Use UI paths like:
    - "Tool:SubTool:Duplicate"
    - "Document:Export"
    - "Render:BPR"
    """
    client = ctx.request_context.lifespan_context.client
    try:
        result = await client.press(ui_path)
        return {"success": True, "result": result}
    except Exception as e:
        logger.error(f"Failed to press button: {e}")
        return {"success": False, "error": str(e)}


@mcp.tool()
async def zbrush_get_ui_value(ui_path: str, ctx: Context) -> dict:
    """Get a ZBrush UI slider/value."""
    client = ctx.request_context.lifespan_context.client
    try:
        value = await client.get_value(ui_path)
        return {"path": ui_path, "value": value}
    except Exception as e:
        logger.error(f"Failed to get UI value: {e}")
        return {"error": str(e)}


@mcp.tool()
async def zbrush_set_ui_value(ui_path: str, value: float, ctx: Context) -> dict:
    """Set a ZBrush UI slider/value."""
    client = ctx.request_context.lifespan_context.client
    try:
        result = await client.set_value(ui_path, value)
        return {"success": True, "result": result}
    except Exception as e:
        logger.error(f"Failed to set UI value: {e}")
        return {"success": False, "error": str(e)}


# =============================================================================
# Main
# =============================================================================

def main():
    """Run the ZBrush MCP server."""
    logger.info("Starting ZBrush MCP server")
    mcp.run()


if __name__ == "__main__":
    main()
