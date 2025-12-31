"""Bridge module for communication between MCP server and ZBrush.

Supports multiple communication modes:
- Socket: TCP socket connection to ZBrush plugin
- File: File-based polling for command/response
- Batch: Launch ZBrush in batch mode for each command
"""

import asyncio
import json
import os
import socket
import subprocess
import tempfile
import time
import uuid
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any, Dict, Optional

from ..models import BridgeMode, ConnectionConfig


class BridgeError(Exception):
    """Exception raised for bridge communication errors."""
    pass


class ZBrushBridge(ABC):
    """Abstract base class for ZBrush communication bridges."""
    
    @abstractmethod
    async def connect(self) -> bool:
        """Establish connection to ZBrush."""
        pass
    
    @abstractmethod
    async def disconnect(self) -> None:
        """Close connection to ZBrush."""
        pass
    
    @abstractmethod
    async def send_command(self, command_type: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Send a command to ZBrush and return the response."""
        pass
    
    @abstractmethod
    def is_connected(self) -> bool:
        """Check if connection is active."""
        pass


class SocketBridge(ZBrushBridge):
    """Socket-based communication with ZBrush plugin.
    
    The ZBrush plugin runs a TCP server that accepts JSON commands
    and returns JSON responses.
    """
    
    def __init__(self, host: str = "localhost", port: int = 9876, timeout: float = 30.0):
        self.host = host
        self.port = port
        self.timeout = timeout
        self._socket: Optional[socket.socket] = None
        self._connected = False
        self._lock = asyncio.Lock()
    
    async def connect(self) -> bool:
        """Connect to ZBrush socket server."""
        try:
            loop = asyncio.get_event_loop()
            self._socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self._socket.settimeout(self.timeout)
            
            # Connect in executor to not block
            await loop.run_in_executor(
                None,
                self._socket.connect,
                (self.host, self.port)
            )
            
            self._connected = True
            return True
        except Exception as e:
            self._connected = False
            raise BridgeError(f"Failed to connect to ZBrush at {self.host}:{self.port}: {e}")
    
    async def disconnect(self) -> None:
        """Close socket connection."""
        if self._socket:
            try:
                self._socket.close()
            except Exception:
                pass
            self._socket = None
        self._connected = False
    
    async def send_command(self, command_type: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Send command over socket and receive response."""
        if not self._connected:
            await self.connect()
        
        async with self._lock:
            try:
                command = {
                    "type": command_type,
                    "params": params or {}
                }
                
                message = json.dumps(command).encode('utf-8')
                
                loop = asyncio.get_event_loop()
                
                # Send command
                await loop.run_in_executor(None, self._socket.sendall, message)
                
                # Receive response
                response_data = b""
                while True:
                    chunk = await loop.run_in_executor(None, self._socket.recv, 8192)
                    if not chunk:
                        break
                    response_data += chunk
                    
                    # Try to parse - if successful, we have complete response
                    try:
                        response = json.loads(response_data.decode('utf-8'))
                        return response
                    except json.JSONDecodeError:
                        continue
                
                raise BridgeError("Connection closed before complete response")
                
            except socket.timeout:
                raise BridgeError(f"Command '{command_type}' timed out after {self.timeout}s")
            except Exception as e:
                self._connected = False
                raise BridgeError(f"Command '{command_type}' failed: {e}")
    
    def is_connected(self) -> bool:
        """Check if socket is connected."""
        return self._connected and self._socket is not None


class FileBridge(ZBrushBridge):
    """File-based communication with ZBrush plugin.
    
    Commands are written to a file, and the ZBrush plugin polls
    for new commands and writes responses to another file.
    """
    
    def __init__(self, file_dir: Optional[str] = None, timeout: float = 30.0, poll_interval: float = 0.1):
        self.file_dir = Path(file_dir) if file_dir else Path(tempfile.gettempdir()) / "zbrush_mcp"
        self.timeout = timeout
        self.poll_interval = poll_interval
        self._connected = False
        
        # File paths
        self.command_file = self.file_dir / "command.json"
        self.response_file = self.file_dir / "response.json"
        self.status_file = self.file_dir / "status.json"
    
    async def connect(self) -> bool:
        """Initialize file-based communication."""
        try:
            # Create directory if needed
            self.file_dir.mkdir(parents=True, exist_ok=True)
            
            # Clean up any stale files
            for f in [self.command_file, self.response_file]:
                if f.exists():
                    f.unlink()
            
            # Write status file to indicate we're ready
            status = {"mcp_ready": True, "timestamp": time.time()}
            self.status_file.write_text(json.dumps(status))
            
            # Wait for ZBrush to acknowledge (check for its status)
            start = time.time()
            while time.time() - start < self.timeout:
                if self._check_zbrush_ready():
                    self._connected = True
                    return True
                await asyncio.sleep(self.poll_interval)
            
            raise BridgeError("ZBrush plugin not responding")
            
        except Exception as e:
            raise BridgeError(f"Failed to initialize file bridge: {e}")
    
    def _check_zbrush_ready(self) -> bool:
        """Check if ZBrush plugin is ready."""
        try:
            if self.status_file.exists():
                status = json.loads(self.status_file.read_text())
                return status.get("zbrush_ready", False)
        except Exception:
            pass
        return False
    
    async def disconnect(self) -> None:
        """Clean up file bridge."""
        try:
            # Signal disconnection
            status = {"mcp_ready": False, "timestamp": time.time()}
            self.status_file.write_text(json.dumps(status))
        except Exception:
            pass
        self._connected = False
    
    async def send_command(self, command_type: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Send command via file and poll for response."""
        if not self._connected:
            await self.connect()
        
        command_id = str(uuid.uuid4())
        
        try:
            # Write command file
            command = {
                "id": command_id,
                "type": command_type,
                "params": params or {},
                "timestamp": time.time()
            }
            self.command_file.write_text(json.dumps(command))
            
            # Poll for response
            start = time.time()
            while time.time() - start < self.timeout:
                if self.response_file.exists():
                    try:
                        response = json.loads(self.response_file.read_text())
                        if response.get("id") == command_id:
                            # Clean up
                            self.response_file.unlink()
                            self.command_file.unlink()
                            return response
                    except json.JSONDecodeError:
                        pass
                
                await asyncio.sleep(self.poll_interval)
            
            raise BridgeError(f"Command '{command_type}' timed out after {self.timeout}s")
            
        except BridgeError:
            raise
        except Exception as e:
            raise BridgeError(f"Command '{command_type}' failed: {e}")
    
    def is_connected(self) -> bool:
        """Check if file bridge is active."""
        return self._connected and self._check_zbrush_ready()


class BatchBridge(ZBrushBridge):
    """Batch mode communication - launches ZBrush for each command.
    
    Each command launches ZBrush in batch mode with a script,
    waits for completion, and reads the result.
    
    This is the slowest but most isolated mode.
    """
    
    def __init__(self, zbrush_path: Optional[str] = None, timeout: float = 60.0):
        self.zbrush_path = zbrush_path or self._find_zbrush()
        self.timeout = timeout
        self._connected = False
        self._temp_dir = Path(tempfile.gettempdir()) / "zbrush_mcp_batch"
    
    def _find_zbrush(self) -> str:
        """Attempt to find ZBrush executable."""
        # Common installation paths
        candidates = []
        
        if os.name == 'nt':  # Windows
            candidates = [
                r"C:\Program Files\Maxon ZBrush 2026\ZBrush.exe",
                r"C:\Program Files\Maxon ZBrush 2025\ZBrush.exe",
                r"C:\Program Files\Maxon ZBrush 2024\ZBrush.exe",
                r"C:\Program Files\Pixologic\ZBrush 2022\ZBrush.exe",
            ]
        else:  # macOS
            candidates = [
                "/Applications/Maxon ZBrush 2026/ZBrush.app/Contents/MacOS/ZBrush",
                "/Applications/Maxon ZBrush 2025/ZBrush.app/Contents/MacOS/ZBrush",
                "/Applications/Maxon ZBrush 2024/ZBrush.app/Contents/MacOS/ZBrush",
                "/Applications/ZBrush 2022/ZBrush.app/Contents/MacOS/ZBrush",
            ]
        
        for path in candidates:
            if os.path.exists(path):
                return path
        
        # Try environment variable
        env_path = os.environ.get("ZBRUSH_PATH")
        if env_path and os.path.exists(env_path):
            return env_path
        
        raise BridgeError(
            "Could not find ZBrush. Set ZBRUSH_PATH environment variable "
            "or pass zbrush_path to configuration."
        )
    
    async def connect(self) -> bool:
        """Verify ZBrush path exists."""
        if not os.path.exists(self.zbrush_path):
            raise BridgeError(f"ZBrush not found at: {self.zbrush_path}")
        
        self._temp_dir.mkdir(parents=True, exist_ok=True)
        self._connected = True
        return True
    
    async def disconnect(self) -> None:
        """Clean up batch bridge."""
        self._connected = False
    
    async def send_command(self, command_type: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Execute command by launching ZBrush in batch mode."""
        if not self._connected:
            await self.connect()
        
        command_id = str(uuid.uuid4())
        script_path = self._temp_dir / f"cmd_{command_id}.py"
        result_path = self._temp_dir / f"result_{command_id}.json"
        
        try:
            # Generate Python script for ZBrush to execute
            script = self._generate_script(command_type, params or {}, str(result_path))
            script_path.write_text(script)
            
            # Launch ZBrush in batch mode
            process = await asyncio.create_subprocess_exec(
                self.zbrush_path,
                "-batch",
                "-script", str(script_path),
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            try:
                await asyncio.wait_for(process.wait(), timeout=self.timeout)
            except asyncio.TimeoutError:
                process.kill()
                raise BridgeError(f"Command '{command_type}' timed out after {self.timeout}s")
            
            # Read result
            if result_path.exists():
                response = json.loads(result_path.read_text())
                return response
            else:
                raise BridgeError(f"Command '{command_type}' did not produce result")
                
        finally:
            # Clean up
            for f in [script_path, result_path]:
                if f.exists():
                    try:
                        f.unlink()
                    except Exception:
                        pass
    
    def _generate_script(self, command_type: str, params: Dict[str, Any], result_path: str) -> str:
        """Generate Python script for ZBrush to execute."""
        # This generates a script that will be run inside ZBrush
        return f'''
import json
from zbrush import commands as zbc

def execute_command():
    command_type = {repr(command_type)}
    params = {json.dumps(params)}
    result_path = {repr(result_path)}
    
    try:
        # Import the command handler
        from zbrush_mcp_plugin import handlers
        result = handlers.handle_command(command_type, params)
        
        with open(result_path, 'w') as f:
            json.dump({{
                "status": "success",
                "result": result
            }}, f)
            
    except Exception as e:
        with open(result_path, 'w') as f:
            json.dump({{
                "status": "error",
                "message": str(e)
            }}, f)

execute_command()
'''
    
    def is_connected(self) -> bool:
        """Check if batch bridge is ready."""
        return self._connected


def create_bridge(config: ConnectionConfig) -> ZBrushBridge:
    """Factory function to create appropriate bridge based on config."""
    if config.bridge_mode == BridgeMode.SOCKET:
        return SocketBridge(
            host=config.host,
            port=config.port,
            timeout=config.timeout
        )
    elif config.bridge_mode == BridgeMode.FILE:
        return FileBridge(
            file_dir=config.file_dir,
            timeout=config.timeout
        )
    elif config.bridge_mode == BridgeMode.BATCH:
        return BatchBridge(
            zbrush_path=config.zbrush_path,
            timeout=config.timeout
        )
    else:
        raise ValueError(f"Unknown bridge mode: {config.bridge_mode}")
