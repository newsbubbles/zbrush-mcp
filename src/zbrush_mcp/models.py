"""Pydantic models for ZBrush MCP client requests and responses."""

from typing import Optional, Literal, List, Dict, Any
from pydantic import BaseModel, Field
from enum import Enum


# =============================================================================
# Enums
# =============================================================================

class BridgeMode(str, Enum):
    """Communication bridge mode between MCP server and ZBrush."""
    SOCKET = "socket"
    FILE = "file"
    BATCH = "batch"


class BrushType(str, Enum):
    """Common ZBrush brush types."""
    STANDARD = "Standard"
    CLAY = "Clay"
    CLAY_BUILDUP = "ClayBuildup"
    MOVE = "Move"
    SMOOTH = "Smooth"
    INFLATE = "Inflate"
    PINCH = "Pinch"
    FLATTEN = "Flatten"
    TRIM_DYNAMIC = "TrimDynamic"
    DAM_STANDARD = "DamStandard"
    SNAKE_HOOK = "SnakeHook"
    MASK = "Mask"
    MASK_PEN = "MaskPen"
    MASK_LASSO = "MaskLasso"
    ZMODELER = "ZModeler"
    CURVE = "Curve"


class ExportFormat(str, Enum):
    """Supported mesh export formats."""
    OBJ = "obj"
    FBX = "fbx"
    STL = "stl"
    PLY = "ply"
    MA = "ma"
    GOZ = "goz"


class ImageFormat(str, Enum):
    """Supported image export formats."""
    PNG = "png"
    PSD = "psd"
    JPG = "jpg"
    BMP = "bmp"
    TIF = "tif"


class MapType(str, Enum):
    """Types of texture maps that can be generated."""
    NORMAL = "normal"
    DISPLACEMENT = "displacement"
    AO = "ao"
    CAVITY = "cavity"
    MASK = "mask"


# =============================================================================
# Base Models
# =============================================================================

class ZBrushResponse(BaseModel):
    """Base response from ZBrush commands."""
    success: bool = Field(..., description="Whether the command succeeded")
    message: Optional[str] = Field(None, description="Status message or error description")
    data: Optional[Dict[str, Any]] = Field(None, description="Additional response data")


class Vector3(BaseModel):
    """3D vector for positions, rotations, scales."""
    x: float = Field(0.0, description="X component")
    y: float = Field(0.0, description="Y component")
    z: float = Field(0.0, description="Z component")


class Color(BaseModel):
    """RGB color value."""
    r: float = Field(0.0, ge=0.0, le=1.0, description="Red component (0-1)")
    g: float = Field(0.0, ge=0.0, le=1.0, description="Green component (0-1)")
    b: float = Field(0.0, ge=0.0, le=1.0, description="Blue component (0-1)")


class StrokePoint(BaseModel):
    """A single point in a sculpting stroke."""
    x: float = Field(..., description="X canvas coordinate")
    y: float = Field(..., description="Y canvas coordinate")
    pressure: float = Field(1.0, ge=0.0, le=1.0, description="Pressure value (0-1)")


# =============================================================================
# Scene/Project Management Models
# =============================================================================

class NewDocumentRequest(BaseModel):
    """Request to create a new ZBrush document."""
    width: int = Field(2048, ge=256, le=8192, description="Document width in pixels")
    height: int = Field(2048, ge=256, le=8192, description="Document height in pixels")
    clear_existing: bool = Field(True, description="Whether to clear existing content")


class LoadProjectRequest(BaseModel):
    """Request to load a ZBrush project file."""
    filepath: str = Field(..., description="Path to the ZBrush project file (.ZPR)")


class SaveProjectRequest(BaseModel):
    """Request to save the current project."""
    filepath: Optional[str] = Field(None, description="Path to save to (None for current path)")
    save_as: bool = Field(False, description="Whether to use SaveAs dialog")


class DocumentSettingsRequest(BaseModel):
    """Request to modify document settings."""
    background_color: Optional[Color] = Field(None, description="Background color")
    border_color: Optional[Color] = Field(None, description="Border color")
    width: Optional[int] = Field(None, ge=256, le=8192, description="New width")
    height: Optional[int] = Field(None, ge=256, le=8192, description="New height")


class DocumentInfo(BaseModel):
    """Information about the current document."""
    width: int = Field(..., description="Document width")
    height: int = Field(..., description="Document height")
    filepath: Optional[str] = Field(None, description="Current project filepath")
    modified: bool = Field(False, description="Whether document has unsaved changes")


# =============================================================================
# Subtool Management Models
# =============================================================================

class SubtoolInfo(BaseModel):
    """Information about a single subtool."""
    index: int = Field(..., description="Subtool index")
    name: str = Field(..., description="Subtool name")
    visible: bool = Field(True, description="Whether subtool is visible")
    poly_count: Optional[int] = Field(None, description="Polygon count")
    subdivision_level: Optional[int] = Field(None, description="Current subdivision level")


class ListSubtoolsRequest(BaseModel):
    """Request to list all subtools."""
    include_hidden: bool = Field(True, description="Include hidden subtools")
    include_poly_count: bool = Field(False, description="Include polygon counts (slower)")


class ListSubtoolsResponse(BaseModel):
    """Response containing subtool list."""
    subtools: List[SubtoolInfo] = Field(..., description="List of subtools")
    active_index: int = Field(..., description="Currently selected subtool index")
    total_count: int = Field(..., description="Total number of subtools")


class SelectSubtoolRequest(BaseModel):
    """Request to select a subtool."""
    index: Optional[int] = Field(None, description="Subtool index to select")
    name: Optional[str] = Field(None, description="Subtool name to select (alternative to index)")


class CreateSubtoolRequest(BaseModel):
    """Request to create a new subtool."""
    primitive: Literal["sphere", "cube", "cylinder", "plane", "cone", "torus"] = Field(
        "sphere", description="Primitive type to create"
    )
    name: Optional[str] = Field(None, description="Name for the new subtool")
    append: bool = Field(True, description="Append as new subtool vs replace current")


class DuplicateSubtoolRequest(BaseModel):
    """Request to duplicate a subtool."""
    source_index: Optional[int] = Field(None, description="Index of subtool to duplicate (None=current)")
    new_name: Optional[str] = Field(None, description="Name for the duplicate")


class DeleteSubtoolRequest(BaseModel):
    """Request to delete a subtool."""
    index: Optional[int] = Field(None, description="Index of subtool to delete (None=current)")
    confirm: bool = Field(True, description="Skip confirmation dialog")


class SubtoolVisibilityRequest(BaseModel):
    """Request to change subtool visibility."""
    index: Optional[int] = Field(None, description="Subtool index (None=current)")
    visible: bool = Field(..., description="Whether to show or hide")


class RenameSubtoolRequest(BaseModel):
    """Request to rename a subtool."""
    index: Optional[int] = Field(None, description="Subtool index (None=current)")
    new_name: str = Field(..., description="New name for the subtool")


# =============================================================================
# Transform Models
# =============================================================================

class TransformInfo(BaseModel):
    """Current transform state of a subtool."""
    position: Vector3 = Field(..., description="World position")
    rotation: Vector3 = Field(..., description="Rotation in degrees")
    scale: Vector3 = Field(..., description="Scale factors")


class GetTransformRequest(BaseModel):
    """Request to get transform of a subtool."""
    subtool_index: Optional[int] = Field(None, description="Subtool index (None=current)")


class SetTransformRequest(BaseModel):
    """Request to set transform of a subtool."""
    subtool_index: Optional[int] = Field(None, description="Subtool index (None=current)")
    position: Optional[Vector3] = Field(None, description="New position")
    rotation: Optional[Vector3] = Field(None, description="New rotation in degrees")
    scale: Optional[Vector3] = Field(None, description="New scale")


class MoveRequest(BaseModel):
    """Request to move a subtool by offset."""
    subtool_index: Optional[int] = Field(None, description="Subtool index (None=current)")
    offset: Vector3 = Field(..., description="Movement offset")


class RotateRequest(BaseModel):
    """Request to rotate a subtool."""
    subtool_index: Optional[int] = Field(None, description="Subtool index (None=current)")
    angles: Vector3 = Field(..., description="Rotation angles in degrees")
    center: Optional[Vector3] = Field(None, description="Rotation center (None=object center)")


class ScaleRequest(BaseModel):
    """Request to scale a subtool."""
    subtool_index: Optional[int] = Field(None, description="Subtool index (None=current)")
    factors: Vector3 = Field(..., description="Scale factors")
    uniform: bool = Field(False, description="If True, use X factor for all axes")


# =============================================================================
# Sculpting Models
# =============================================================================

class SelectBrushRequest(BaseModel):
    """Request to select a sculpting brush."""
    brush_name: str = Field(..., description="Name of the brush to select")


class BrushSettingsRequest(BaseModel):
    """Request to modify brush settings."""
    size: Optional[int] = Field(None, ge=1, le=500, description="Brush size")
    intensity: Optional[float] = Field(None, ge=0.0, le=1.0, description="Brush intensity (Z Intensity)")
    focal_shift: Optional[int] = Field(None, ge=-100, le=100, description="Focal shift")
    zadd: Optional[bool] = Field(None, description="Add mode (vs subtract)")
    zsub: Optional[bool] = Field(None, description="Subtract mode")
    rgb: Optional[bool] = Field(None, description="Enable RGB painting")
    color: Optional[Color] = Field(None, description="Brush color for RGB mode")


class BrushSettings(BaseModel):
    """Current brush settings."""
    name: str = Field(..., description="Current brush name")
    size: int = Field(..., description="Brush size")
    intensity: float = Field(..., description="Brush intensity")
    focal_shift: int = Field(..., description="Focal shift")
    zadd: bool = Field(..., description="Add mode enabled")
    zsub: bool = Field(..., description="Subtract mode enabled")
    rgb: bool = Field(..., description="RGB painting enabled")
    color: Color = Field(..., description="Current brush color")


class PerformStrokeRequest(BaseModel):
    """Request to perform a sculpting stroke."""
    points: List[StrokePoint] = Field(..., min_length=2, description="Stroke points")
    brush_name: Optional[str] = Field(None, description="Brush to use (None=current)")
    brush_size: Optional[int] = Field(None, description="Override brush size")
    brush_intensity: Optional[float] = Field(None, description="Override intensity")


class PerformStrokesRequest(BaseModel):
    """Request to perform multiple sculpting strokes."""
    strokes: List[List[StrokePoint]] = Field(..., description="List of strokes, each a list of points")
    brush_name: Optional[str] = Field(None, description="Brush to use for all strokes")


# =============================================================================
# Mesh Operations Models
# =============================================================================

class SubdivideRequest(BaseModel):
    """Request to subdivide mesh."""
    subtool_index: Optional[int] = Field(None, description="Subtool index (None=current)")
    levels: int = Field(1, ge=1, le=5, description="Number of subdivision levels to add")
    smooth: bool = Field(True, description="Apply smoothing during subdivision")


class DecimateRequest(BaseModel):
    """Request to decimate/reduce mesh."""
    subtool_index: Optional[int] = Field(None, description="Subtool index (None=current)")
    target_percentage: float = Field(50.0, ge=1.0, le=100.0, description="Target polygon percentage")
    keep_uvs: bool = Field(True, description="Preserve UVs during decimation")


class MeshInfo(BaseModel):
    """Information about mesh geometry."""
    poly_count: int = Field(..., description="Number of polygons")
    vertex_count: int = Field(..., description="Number of vertices")
    subdivision_level: int = Field(..., description="Current subdivision level")
    max_subdivision_level: int = Field(..., description="Maximum subdivision level")
    is_polymesh: bool = Field(..., description="Whether mesh is PolyMesh3D")
    is_watertight: bool = Field(..., description="Whether mesh is watertight/solid")
    surface_area: Optional[float] = Field(None, description="Surface area")
    volume: Optional[float] = Field(None, description="Volume (if watertight)")


class GetMeshInfoRequest(BaseModel):
    """Request to get mesh information."""
    subtool_index: Optional[int] = Field(None, description="Subtool index (None=current)")
    include_geometry_stats: bool = Field(True, description="Include area/volume calculations")


class DynameshRequest(BaseModel):
    """Request to apply Dynamesh."""
    subtool_index: Optional[int] = Field(None, description="Subtool index (None=current)")
    resolution: int = Field(128, ge=8, le=2048, description="Dynamesh resolution")
    blur: int = Field(0, ge=0, le=10, description="Blur amount")
    project: bool = Field(True, description="Project details")


class ZRemesherRequest(BaseModel):
    """Request to apply ZRemesher."""
    subtool_index: Optional[int] = Field(None, description="Subtool index (None=current)")
    target_poly_count: int = Field(5000, ge=100, description="Target polygon count (in thousands)")
    adaptive: bool = Field(True, description="Use adaptive size")
    keep_groups: bool = Field(False, description="Preserve polygroups")
    keep_creases: bool = Field(False, description="Preserve creases")


# =============================================================================
# Masking Models
# =============================================================================

class MaskAllRequest(BaseModel):
    """Request to mask entire mesh."""
    subtool_index: Optional[int] = Field(None, description="Subtool index (None=current)")
    intensity: float = Field(1.0, ge=0.0, le=1.0, description="Mask intensity")


class ClearMaskRequest(BaseModel):
    """Request to clear mask."""
    subtool_index: Optional[int] = Field(None, description="Subtool index (None=current)")


class InvertMaskRequest(BaseModel):
    """Request to invert mask."""
    subtool_index: Optional[int] = Field(None, description="Subtool index (None=current)")


class MaskByFeatureRequest(BaseModel):
    """Request to mask by geometric feature."""
    subtool_index: Optional[int] = Field(None, description="Subtool index (None=current)")
    feature: Literal["cavity", "peaks", "border", "polygroups"] = Field(
        ..., description="Feature type to mask"
    )
    intensity: float = Field(1.0, ge=0.0, le=1.0, description="Mask intensity")


class BlurMaskRequest(BaseModel):
    """Request to blur/soften mask."""
    subtool_index: Optional[int] = Field(None, description="Subtool index (None=current)")
    iterations: int = Field(1, ge=1, le=100, description="Number of blur iterations")


class SharpenMaskRequest(BaseModel):
    """Request to sharpen mask."""
    subtool_index: Optional[int] = Field(None, description="Subtool index (None=current)")
    iterations: int = Field(1, ge=1, le=100, description="Number of sharpen iterations")


class GrowMaskRequest(BaseModel):
    """Request to grow mask."""
    subtool_index: Optional[int] = Field(None, description="Subtool index (None=current)")
    iterations: int = Field(1, ge=1, le=100, description="Number of grow iterations")


class ShrinkMaskRequest(BaseModel):
    """Request to shrink mask."""
    subtool_index: Optional[int] = Field(None, description="Subtool index (None=current)")
    iterations: int = Field(1, ge=1, le=100, description="Number of shrink iterations")


# =============================================================================
# Material/Texture Models
# =============================================================================

class ApplyMaterialRequest(BaseModel):
    """Request to apply a material."""
    material_name: str = Field(..., description="Name of the material to apply")
    subtool_index: Optional[int] = Field(None, description="Subtool index (None=current)")


class FillColorRequest(BaseModel):
    """Request to fill with color (polypaint)."""
    color: Color = Field(..., description="Color to fill with")
    subtool_index: Optional[int] = Field(None, description="Subtool index (None=current)")
    fill_mode: Literal["object", "mask", "visible"] = Field(
        "object", description="What to fill"
    )


class GenerateMapRequest(BaseModel):
    """Request to generate a texture map."""
    map_type: MapType = Field(..., description="Type of map to generate")
    subtool_index: Optional[int] = Field(None, description="Subtool index (None=current)")
    resolution: int = Field(2048, ge=256, le=8192, description="Map resolution")
    filepath: Optional[str] = Field(None, description="Path to save map (None=don't save)")


class GenerateMapResponse(BaseModel):
    """Response from map generation."""
    success: bool = Field(..., description="Whether generation succeeded")
    map_type: MapType = Field(..., description="Type of map generated")
    filepath: Optional[str] = Field(None, description="Path where map was saved")
    resolution: int = Field(..., description="Map resolution")


# =============================================================================
# Render/Export Models
# =============================================================================

class RenderBPRRequest(BaseModel):
    """Request to perform BPR render."""
    subsample: int = Field(1, ge=1, le=8, description="Antialiasing subsample level")
    shadows: bool = Field(True, description="Enable shadows")
    ao: bool = Field(True, description="Enable ambient occlusion")
    sss: bool = Field(False, description="Enable subsurface scattering")


class ExportViewportRequest(BaseModel):
    """Request to export viewport image."""
    filepath: str = Field(..., description="Path to save the image")
    format: ImageFormat = Field(ImageFormat.PNG, description="Image format")
    render_bpr: bool = Field(False, description="Perform BPR render before export")
    max_size: Optional[int] = Field(None, ge=100, le=4096, description="Max dimension (resize if larger)")


class ViewportImageResponse(BaseModel):
    """Response with viewport image data."""
    success: bool = Field(..., description="Whether capture succeeded")
    width: int = Field(..., description="Image width")
    height: int = Field(..., description="Image height")
    filepath: Optional[str] = Field(None, description="Path where image was saved")
    format: ImageFormat = Field(..., description="Image format")


class ExportMeshRequest(BaseModel):
    """Request to export mesh."""
    filepath: str = Field(..., description="Path to save the mesh")
    format: ExportFormat = Field(ExportFormat.OBJ, description="Export format")
    subtool_index: Optional[int] = Field(None, description="Subtool to export (None=all visible)")
    export_all: bool = Field(False, description="Export all subtools")
    include_polypaint: bool = Field(True, description="Include vertex colors")
    include_uvs: bool = Field(True, description="Include UV coordinates")


# =============================================================================
# Timeline/Animation Models
# =============================================================================

class TimelineInfo(BaseModel):
    """Information about the timeline."""
    current_frame: int = Field(..., description="Current frame number")
    total_frames: int = Field(..., description="Total number of frames")
    keyframe_count: int = Field(..., description="Number of keyframes")
    fps: int = Field(..., description="Frames per second")


class SetTimelineFrameRequest(BaseModel):
    """Request to set timeline frame."""
    frame: int = Field(..., ge=0, description="Frame number to go to")


class CreateKeyframeRequest(BaseModel):
    """Request to create a keyframe."""
    frame: Optional[int] = Field(None, description="Frame number (None=current frame)")
    subtool_index: Optional[int] = Field(None, description="Subtool index (None=current)")


class DeleteKeyframeRequest(BaseModel):
    """Request to delete a keyframe."""
    frame: int = Field(..., description="Frame number of keyframe to delete")
    subtool_index: Optional[int] = Field(None, description="Subtool index (None=current)")


class RenderTurntableRequest(BaseModel):
    """Request to render turntable animation."""
    output_dir: str = Field(..., description="Directory to save frames")
    frames: int = Field(36, ge=4, le=360, description="Number of frames")
    format: ImageFormat = Field(ImageFormat.PNG, description="Image format")
    render_bpr: bool = Field(True, description="Use BPR render")


# =============================================================================
# Batch Operations Models
# =============================================================================

class BatchDecimateRequest(BaseModel):
    """Request to decimate multiple subtools."""
    subtool_indices: Optional[List[int]] = Field(None, description="Indices to process (None=all)")
    target_percentage: float = Field(50.0, ge=1.0, le=100.0, description="Target polygon percentage")
    skip_hidden: bool = Field(True, description="Skip hidden subtools")


class BatchExportRequest(BaseModel):
    """Request to export multiple subtools."""
    output_dir: str = Field(..., description="Directory to save exports")
    format: ExportFormat = Field(ExportFormat.OBJ, description="Export format")
    subtool_indices: Optional[List[int]] = Field(None, description="Indices to export (None=all)")
    skip_hidden: bool = Field(True, description="Skip hidden subtools")
    name_prefix: str = Field("", description="Prefix for filenames")


class BatchOperationResult(BaseModel):
    """Result of a batch operation."""
    total: int = Field(..., description="Total items processed")
    succeeded: int = Field(..., description="Number of successes")
    failed: int = Field(..., description="Number of failures")
    results: List[Dict[str, Any]] = Field(..., description="Per-item results")


class BatchSubdivideRequest(BaseModel):
    """Request to subdivide multiple subtools."""
    subtool_indices: Optional[List[int]] = Field(None, description="Indices to process (None=all)")
    levels: int = Field(1, ge=1, le=3, description="Subdivision levels to add")
    skip_hidden: bool = Field(True, description="Skip hidden subtools")


class BatchApplyMaterialRequest(BaseModel):
    """Request to apply material to multiple subtools."""
    material_name: str = Field(..., description="Material to apply")
    subtool_indices: Optional[List[int]] = Field(None, description="Indices to process (None=all)")
    skip_hidden: bool = Field(True, description="Skip hidden subtools")


# =============================================================================
# System/Connection Models
# =============================================================================

class ZBrushInfo(BaseModel):
    """Information about ZBrush instance."""
    version: str = Field(..., description="ZBrush version")
    platform: str = Field(..., description="Operating system")
    memory_used: Optional[int] = Field(None, description="Memory usage in MB")
    is_connected: bool = Field(..., description="Whether connection is active")


class ConnectionConfig(BaseModel):
    """Configuration for ZBrush connection."""
    bridge_mode: BridgeMode = Field(BridgeMode.SOCKET, description="Communication mode")
    host: str = Field("localhost", description="Host address for socket mode")
    port: int = Field(9876, ge=1024, le=65535, description="Port for socket mode")
    file_dir: Optional[str] = Field(None, description="Directory for file-based communication")
    timeout: float = Field(30.0, ge=1.0, le=300.0, description="Command timeout in seconds")
    zbrush_path: Optional[str] = Field(None, description="Path to ZBrush executable (for batch mode)")
