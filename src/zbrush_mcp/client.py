"""ZBrush MCP Client - Main client for controlling ZBrush programmatically.

This client provides a comprehensive interface to ZBrush through the Python SDK,
organized into logical modules for different categories of operations.

Usage:
    from zbrush_mcp import ZBrushClient, ConnectionConfig, BridgeMode
    
    # Create client with socket bridge (default)
    config = ConnectionConfig(
        bridge_mode=BridgeMode.SOCKET,
        host="localhost",
        port=9876
    )
    client = ZBrushClient(config)
    
    # Connect and use
    await client.connect()
    subtools = await client.subtool.list_subtools(ListSubtoolsRequest())
    await client.disconnect()
"""

import os
from typing import Optional

from .models import (
    BridgeMode,
    ConnectionConfig,
    ZBrushInfo,
)
from .modules import (
    BatchModule,
    BridgeError,
    MaskingModule,
    MaterialModule,
    MeshModule,
    RenderModule,
    SceneModule,
    SculptingModule,
    SubtoolModule,
    TimelineModule,
    TransformModule,
    ZBrushBridge,
    create_bridge,
)


def get_config_from_env() -> ConnectionConfig:
    """Create configuration from environment variables.
    
    Environment variables:
        ZBRUSH_BRIDGE_MODE: socket, file, or batch (default: socket)
        ZBRUSH_HOST: Host for socket mode (default: localhost)
        ZBRUSH_PORT: Port for socket mode (default: 9876)
        ZBRUSH_FILE_DIR: Directory for file mode communication
        ZBRUSH_TIMEOUT: Command timeout in seconds (default: 30)
        ZBRUSH_PATH: Path to ZBrush executable (for batch mode)
    
    Returns:
        ConnectionConfig from environment
    """
    mode_str = os.environ.get("ZBRUSH_BRIDGE_MODE", "socket").lower()
    mode_map = {
        "socket": BridgeMode.SOCKET,
        "file": BridgeMode.FILE,
        "batch": BridgeMode.BATCH,
    }
    bridge_mode = mode_map.get(mode_str, BridgeMode.SOCKET)
    
    return ConnectionConfig(
        bridge_mode=bridge_mode,
        host=os.environ.get("ZBRUSH_HOST", "localhost"),
        port=int(os.environ.get("ZBRUSH_PORT", "9876")),
        file_dir=os.environ.get("ZBRUSH_FILE_DIR"),
        timeout=float(os.environ.get("ZBRUSH_TIMEOUT", "30")),
        zbrush_path=os.environ.get("ZBRUSH_PATH"),
    )


class ZBrushClient:
    """Main client for ZBrush MCP operations.
    
    Provides access to all ZBrush operations through organized modules:
    - scene: Document and project management
    - subtool: Subtool management
    - transform: Position, rotation, scale operations
    - sculpting: Brush and stroke operations
    - mesh: Geometry operations (subdivide, decimate, etc.)
    - masking: Masking operations
    - material: Materials and textures
    - render: Rendering and export
    - timeline: Animation and keyframes
    - batch: Batch operations across multiple subtools
    
    Attributes:
        config: Connection configuration
        scene: Scene management module
        subtool: Subtool management module
        transform: Transform operations module
        sculpting: Sculpting operations module
        mesh: Mesh operations module
        masking: Masking operations module
        material: Material operations module
        render: Render operations module
        timeline: Timeline operations module
        batch: Batch operations module
    """
    
    def __init__(self, config: Optional[ConnectionConfig] = None):
        """Initialize ZBrush client.
        
        Args:
            config: Connection configuration. If None, reads from environment.
        """
        self.config = config or get_config_from_env()
        self._bridge: Optional[ZBrushBridge] = None
        
        # Initialize modules (will be connected when bridge is ready)
        self._init_modules()
    
    def _init_modules(self) -> None:
        """Initialize all operation modules."""
        # Create bridge
        self._bridge = create_bridge(self.config)
        
        # Initialize modules with bridge reference
        self.scene = SceneModule(self._bridge)
        self.subtool = SubtoolModule(self._bridge)
        self.transform = TransformModule(self._bridge)
        self.sculpting = SculptingModule(self._bridge)
        self.mesh = MeshModule(self._bridge)
        self.masking = MaskingModule(self._bridge)
        self.material = MaterialModule(self._bridge)
        self.render = RenderModule(self._bridge)
        self.timeline = TimelineModule(self._bridge)
        self.batch = BatchModule(self._bridge)
    
    async def connect(self) -> bool:
        """Connect to ZBrush.
        
        Returns:
            True if connection successful
            
        Raises:
            BridgeError: If connection fails
        """
        if self._bridge is None:
            self._init_modules()
        return await self._bridge.connect()
    
    async def disconnect(self) -> None:
        """Disconnect from ZBrush."""
        if self._bridge:
            await self._bridge.disconnect()
    
    def is_connected(self) -> bool:
        """Check if connected to ZBrush.
        
        Returns:
            True if connected
        """
        return self._bridge is not None and self._bridge.is_connected()
    
    async def get_info(self) -> ZBrushInfo:
        """Get information about the ZBrush instance.
        
        Returns:
            ZBrush instance information
        """
        response = await self._bridge.send_command("get_zbrush_info")
        if response.get("status") == "error":
            raise RuntimeError(f"Failed to get ZBrush info: {response.get('message')}")
        
        result = response.get("result", {})
        return ZBrushInfo(
            version=result.get("version", "Unknown"),
            platform=result.get("platform", "Unknown"),
            memory_used=result.get("memory_used"),
            is_connected=True,
        )
    
    async def execute_raw(self, command: str, params: Optional[dict] = None) -> dict:
        """Execute a raw command (for advanced usage).
        
        Args:
            command: Command type to send
            params: Optional parameters
            
        Returns:
            Raw response from ZBrush
        """
        return await self._bridge.send_command(command, params)
    
    async def press(self, ui_path: str) -> dict:
        """Press a UI button/command in ZBrush.
        
        This is a low-level method that directly triggers ZBrush UI commands.
        
        Args:
            ui_path: Path to the UI element (e.g., "Tool:SubTool:Duplicate")
            
        Returns:
            Response from ZBrush
        """
        return await self._bridge.send_command("press", {"path": ui_path})
    
    async def get_value(self, ui_path: str) -> float:
        """Get a UI slider/value in ZBrush.
        
        Args:
            ui_path: Path to the UI element
            
        Returns:
            Current value
        """
        response = await self._bridge.send_command("get", {"path": ui_path})
        if response.get("status") == "error":
            raise RuntimeError(f"Failed to get value: {response.get('message')}")
        return response.get("result", {}).get("value", 0)
    
    async def set_value(self, ui_path: str, value: float) -> dict:
        """Set a UI slider/value in ZBrush.
        
        Args:
            ui_path: Path to the UI element
            value: Value to set
            
        Returns:
            Response from ZBrush
        """
        return await self._bridge.send_command("set", {"path": ui_path, "value": value})
    
    async def __aenter__(self) -> "ZBrushClient":
        """Async context manager entry."""
        await self.connect()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None:
        """Async context manager exit."""
        await self.disconnect()
