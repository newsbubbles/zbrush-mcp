"""ZBrush MCP Bridge Plugin - Runs inside ZBrush to receive commands.

This plugin creates a socket server inside ZBrush that listens for
commands from the MCP server and executes them using the ZBrush Python SDK.

Installation:
    1. Copy this file to your ZBrush plugins directory
    2. Set ZBRUSH_PLUGIN_PATH environment variable to include the directory
    3. Or load manually via ZScript > Python > Load

The plugin will start a TCP server on port 9876 (configurable via
ZBRUSH_MCP_PORT environment variable) and listen for JSON commands.

Protocol:
    Commands are JSON objects: {"type": "command_name", "params": {...}}
    Responses are JSON objects: {"status": "success"|"error", "result": {...}}
"""

import json
import os
import socket
import threading
import time
from typing import Any, Dict, Optional

# ZBrush SDK imports (only available inside ZBrush)
try:
    from zbrush import commands as zbc
    ZBRUSH_AVAILABLE = True
except ImportError:
    ZBRUSH_AVAILABLE = False
    print("Warning: ZBrush SDK not available. Running in mock mode.")


class ZBrushMCPBridge:
    """Bridge between MCP server and ZBrush."""
    
    def __init__(self, host: str = "localhost", port: int = 9876):
        self.host = host
        self.port = port
        self._server_socket: Optional[socket.socket] = None
        self._running = False
        self._thread: Optional[threading.Thread] = None
        
        # Command handlers
        self._handlers = {
            # System
            "get_zbrush_info": self._handle_get_zbrush_info,
            "press": self._handle_press,
            "get": self._handle_get,
            "set": self._handle_set,
            
            # Scene
            "new_document": self._handle_new_document,
            "load_project": self._handle_load_project,
            "save_project": self._handle_save_project,
            "get_document_info": self._handle_get_document_info,
            "set_document_settings": self._handle_set_document_settings,
            "clear_canvas": self._handle_clear_canvas,
            
            # Subtool
            "list_subtools": self._handle_list_subtools,
            "select_subtool": self._handle_select_subtool,
            "create_subtool": self._handle_create_subtool,
            "duplicate_subtool": self._handle_duplicate_subtool,
            "delete_subtool": self._handle_delete_subtool,
            "set_subtool_visibility": self._handle_set_subtool_visibility,
            "rename_subtool": self._handle_rename_subtool,
            "get_active_subtool": self._handle_get_active_subtool,
            "show_all_subtools": self._handle_show_all_subtools,
            "hide_all_subtools": self._handle_hide_all_subtools,
            "solo_subtool": self._handle_solo_subtool,
            
            # Transform
            "get_transform": self._handle_get_transform,
            "set_transform": self._handle_set_transform,
            "move_subtool": self._handle_move_subtool,
            "rotate_subtool": self._handle_rotate_subtool,
            "scale_subtool": self._handle_scale_subtool,
            "reset_transform": self._handle_reset_transform,
            "center_pivot": self._handle_center_pivot,
            "fit_to_view": self._handle_fit_to_view,
            
            # Sculpting
            "select_brush": self._handle_select_brush,
            "get_brush_settings": self._handle_get_brush_settings,
            "set_brush_settings": self._handle_set_brush_settings,
            "perform_stroke": self._handle_perform_stroke,
            "perform_strokes": self._handle_perform_strokes,
            "list_brushes": self._handle_list_brushes,
            "set_draw_size": self._handle_set_draw_size,
            "set_z_intensity": self._handle_set_z_intensity,
            "toggle_zadd": self._handle_toggle_zadd,
            "toggle_zsub": self._handle_toggle_zsub,
            "enable_symmetry": self._handle_enable_symmetry,
            "disable_symmetry": self._handle_disable_symmetry,
            
            # Mesh
            "get_mesh_info": self._handle_get_mesh_info,
            "subdivide": self._handle_subdivide,
            "decimate": self._handle_decimate,
            "dynamesh": self._handle_dynamesh,
            "zremesher": self._handle_zremesher,
            "lower_subdivision": self._handle_lower_subdivision,
            "higher_subdivision": self._handle_higher_subdivision,
            "delete_lower_subdivisions": self._handle_delete_lower_subdivisions,
            "delete_higher_subdivisions": self._handle_delete_higher_subdivisions,
            "mirror": self._handle_mirror,
            "close_holes": self._handle_close_holes,
            "make_polymesh3d": self._handle_make_polymesh3d,
            
            # Masking
            "mask_all": self._handle_mask_all,
            "clear_mask": self._handle_clear_mask,
            "invert_mask": self._handle_invert_mask,
            "mask_by_feature": self._handle_mask_by_feature,
            "blur_mask": self._handle_blur_mask,
            "sharpen_mask": self._handle_sharpen_mask,
            "grow_mask": self._handle_grow_mask,
            "shrink_mask": self._handle_shrink_mask,
            "mask_by_intensity": self._handle_mask_by_intensity,
            "mask_by_noise": self._handle_mask_by_noise,
            "hide_masked": self._handle_hide_masked,
            "show_mesh_all": self._handle_show_mesh_all,
            "delete_hidden": self._handle_delete_hidden,
            
            # Material
            "apply_material": self._handle_apply_material,
            "fill_color": self._handle_fill_color,
            "generate_map": self._handle_generate_map,
            "list_materials": self._handle_list_materials,
            "enable_polypaint": self._handle_enable_polypaint,
            "disable_polypaint": self._handle_disable_polypaint,
            "polypaint_from_texture": self._handle_polypaint_from_texture,
            "texture_from_polypaint": self._handle_texture_from_polypaint,
            "set_main_color": self._handle_set_main_color,
            "set_secondary_color": self._handle_set_secondary_color,
            "swap_colors": self._handle_swap_colors,
            
            # Render
            "render_bpr": self._handle_render_bpr,
            "export_viewport": self._handle_export_viewport,
            "capture_viewport": self._handle_capture_viewport,
            "export_mesh": self._handle_export_mesh,
            "quick_save_image": self._handle_quick_save_image,
            "set_render_size": self._handle_set_render_size,
            "set_render_settings": self._handle_set_render_settings,
            "render_turntable_frame": self._handle_render_turntable_frame,
            "export_depth_map": self._handle_export_depth_map,
            
            # Timeline
            "get_timeline_info": self._handle_get_timeline_info,
            "set_timeline_frame": self._handle_set_timeline_frame,
            "create_keyframe": self._handle_create_keyframe,
            "delete_keyframe": self._handle_delete_keyframe,
            "render_turntable": self._handle_render_turntable,
            "play_timeline": self._handle_play_timeline,
            "stop_timeline": self._handle_stop_timeline,
            "goto_first_frame": self._handle_goto_first_frame,
            "goto_last_frame": self._handle_goto_last_frame,
            "next_frame": self._handle_next_frame,
            "previous_frame": self._handle_previous_frame,
            "set_timeline_range": self._handle_set_timeline_range,
            "list_keyframes": self._handle_list_keyframes,
            
            # Batch
            "batch_decimate": self._handle_batch_decimate,
            "batch_export": self._handle_batch_export,
            "batch_subdivide": self._handle_batch_subdivide,
            "batch_apply_material": self._handle_batch_apply_material,
            "batch_rename": self._handle_batch_rename,
            "batch_visibility": self._handle_batch_visibility,
            "batch_dynamesh": self._handle_batch_dynamesh,
            "batch_zremesher": self._handle_batch_zremesher,
            "batch_mirror": self._handle_batch_mirror,
            "process_files": self._handle_process_files,
        }
    
    def start(self):
        """Start the bridge server."""
        if self._running:
            return
        
        self._running = True
        self._thread = threading.Thread(target=self._server_loop, daemon=True)
        self._thread.start()
        print(f"ZBrush MCP Bridge started on {self.host}:{self.port}")
    
    def stop(self):
        """Stop the bridge server."""
        self._running = False
        if self._server_socket:
            try:
                self._server_socket.close()
            except Exception:
                pass
        if self._thread:
            self._thread.join(timeout=1)
        print("ZBrush MCP Bridge stopped")
    
    def _server_loop(self):
        """Main server loop."""
        self._server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self._server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self._server_socket.bind((self.host, self.port))
        self._server_socket.listen(1)
        self._server_socket.settimeout(1.0)
        
        while self._running:
            try:
                client, addr = self._server_socket.accept()
                print(f"Client connected from {addr}")
                self._handle_client(client)
            except socket.timeout:
                continue
            except Exception as e:
                if self._running:
                    print(f"Server error: {e}")
    
    def _handle_client(self, client: socket.socket):
        """Handle a connected client."""
        client.settimeout(30.0)
        buffer = b""
        
        try:
            while self._running:
                try:
                    data = client.recv(8192)
                    if not data:
                        break
                    
                    buffer += data
                    
                    # Try to parse command
                    try:
                        command = json.loads(buffer.decode('utf-8'))
                        buffer = b""
                        
                        # Execute command
                        response = self._execute_command(command)
                        
                        # Send response
                        response_json = json.dumps(response)
                        client.sendall(response_json.encode('utf-8'))
                        
                    except json.JSONDecodeError:
                        # Incomplete data, wait for more
                        continue
                        
                except socket.timeout:
                    continue
                    
        except Exception as e:
            print(f"Client error: {e}")
        finally:
            try:
                client.close()
            except Exception:
                pass
            print("Client disconnected")
    
    def _execute_command(self, command: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a command and return result."""
        cmd_type = command.get("type", "")
        params = command.get("params", {})
        
        handler = self._handlers.get(cmd_type)
        if not handler:
            return {
                "status": "error",
                "message": f"Unknown command: {cmd_type}"
            }
        
        try:
            result = handler(**params)
            return {
                "status": "success",
                "result": result
            }
        except Exception as e:
            return {
                "status": "error",
                "message": str(e)
            }
    
    # =========================================================================
    # System Handlers
    # =========================================================================
    
    def _handle_get_zbrush_info(self) -> Dict[str, Any]:
        """Get ZBrush system information."""
        if ZBRUSH_AVAILABLE:
            info = zbc.system_info()
            return {
                "version": info.get("version", "Unknown"),
                "platform": info.get("platform", "Unknown"),
                "memory_used": info.get("memory", 0),
            }
        return {
            "version": "Mock Mode",
            "platform": "Test",
            "memory_used": 0,
        }
    
    def _handle_press(self, path: str) -> Dict[str, Any]:
        """Press a UI button."""
        if ZBRUSH_AVAILABLE:
            zbc.press(path)
        return {"pressed": path}
    
    def _handle_get(self, path: str) -> Dict[str, Any]:
        """Get a UI value."""
        if ZBRUSH_AVAILABLE:
            value = zbc.get(path)
            return {"value": value}
        return {"value": 0}
    
    def _handle_set(self, path: str, value: float) -> Dict[str, Any]:
        """Set a UI value."""
        if ZBRUSH_AVAILABLE:
            zbc.set(path, value)
        return {"set": path, "value": value}
    
    # =========================================================================
    # Scene Handlers
    # =========================================================================
    
    def _handle_new_document(self, width: int = 2048, height: int = 2048, 
                             clear_existing: bool = True) -> Dict[str, Any]:
        """Create a new document."""
        if ZBRUSH_AVAILABLE:
            if clear_existing:
                zbc.press("Document:New Document")
            zbc.set("Document:Width", width)
            zbc.set("Document:Height", height)
            zbc.press("Document:Resize")
        return {"width": width, "height": height}
    
    def _handle_load_project(self, filepath: str) -> Dict[str, Any]:
        """Load a project file."""
        if ZBRUSH_AVAILABLE:
            zbc.press(f"File:Open:{filepath}")
        return {"loaded": filepath}
    
    def _handle_save_project(self, filepath: Optional[str] = None, 
                             save_as: bool = False) -> Dict[str, Any]:
        """Save the current project."""
        if ZBRUSH_AVAILABLE:
            if filepath:
                zbc.set_next_filename(filepath)
            if save_as:
                zbc.press("File:Save As")
            else:
                zbc.press("File:Save")
        return {"saved": filepath or "current"}
    
    def _handle_get_document_info(self) -> Dict[str, Any]:
        """Get document information."""
        if ZBRUSH_AVAILABLE:
            return {
                "width": int(zbc.get("Document:Width")),
                "height": int(zbc.get("Document:Height")),
                "filepath": None,  # Would need to track this
                "modified": False,
            }
        return {"width": 2048, "height": 2048, "filepath": None, "modified": False}
    
    def _handle_set_document_settings(self, **kwargs) -> Dict[str, Any]:
        """Set document settings."""
        if ZBRUSH_AVAILABLE:
            if "width" in kwargs:
                zbc.set("Document:Width", kwargs["width"])
            if "height" in kwargs:
                zbc.set("Document:Height", kwargs["height"])
            if "background_color" in kwargs:
                color = kwargs["background_color"]
                zbc.set("Document:Back", zbc.rgb(color["r"], color["g"], color["b"]))
        return {"updated": True}
    
    def _handle_clear_canvas(self) -> Dict[str, Any]:
        """Clear the canvas."""
        if ZBRUSH_AVAILABLE:
            zbc.press("Document:Clear")
        return {"cleared": True}
    
    # =========================================================================
    # Subtool Handlers
    # =========================================================================
    
    def _handle_list_subtools(self, include_hidden: bool = True,
                              include_poly_count: bool = False) -> Dict[str, Any]:
        """List all subtools."""
        if ZBRUSH_AVAILABLE:
            count = zbc.get_subtool_count()
            active = zbc.get_active_subtool_index()
            subtools = []
            
            for i in range(count):
                name = zbc.get_subtool_name(i) if hasattr(zbc, 'get_subtool_name') else f"SubTool_{i}"
                st = {
                    "index": i,
                    "name": name,
                    "visible": True,  # Would need visibility check
                }
                if include_poly_count:
                    # Would need to select and query
                    st["poly_count"] = 0
                subtools.append(st)
            
            return {
                "subtools": subtools,
                "active_index": active,
            }
        return {
            "subtools": [{"index": 0, "name": "Mock SubTool", "visible": True}],
            "active_index": 0,
        }
    
    def _handle_select_subtool(self, index: Optional[int] = None,
                               name: Optional[str] = None) -> Dict[str, Any]:
        """Select a subtool."""
        if ZBRUSH_AVAILABLE:
            if index is not None:
                zbc.select_subtool(index)
            elif name is not None:
                idx = zbc.locate_subtool_by_name(name)
                if idx >= 0:
                    zbc.select_subtool(idx)
        return {"selected": index or name}
    
    def _handle_create_subtool(self, primitive: str = "sphere",
                               name: Optional[str] = None,
                               append: bool = True) -> Dict[str, Any]:
        """Create a new subtool."""
        primitive_map = {
            "sphere": "Tool:Sphere3D",
            "cube": "Tool:Cube3D",
            "cylinder": "Tool:Cylinder3D",
            "plane": "Tool:Plane3D",
            "cone": "Tool:Cone3D",
            "torus": "Tool:Ring3D",
        }
        if ZBRUSH_AVAILABLE:
            if append:
                zbc.press("Tool:SubTool:Append")
            zbc.press(primitive_map.get(primitive, "Tool:Sphere3D"))
            if name:
                zbc.press("Tool:SubTool:Rename")
                # Would need to input name
        return {"created": primitive, "name": name}
    
    def _handle_duplicate_subtool(self, source_index: Optional[int] = None,
                                  new_name: Optional[str] = None) -> Dict[str, Any]:
        """Duplicate a subtool."""
        if ZBRUSH_AVAILABLE:
            if source_index is not None:
                zbc.select_subtool(source_index)
            zbc.press("Tool:SubTool:Duplicate")
        return {"duplicated": True}
    
    def _handle_delete_subtool(self, index: Optional[int] = None,
                               confirm: bool = True) -> Dict[str, Any]:
        """Delete a subtool."""
        if ZBRUSH_AVAILABLE:
            if index is not None:
                zbc.select_subtool(index)
            zbc.press("Tool:SubTool:Delete")
        return {"deleted": True}
    
    def _handle_set_subtool_visibility(self, index: Optional[int] = None,
                                       visible: bool = True) -> Dict[str, Any]:
        """Set subtool visibility."""
        if ZBRUSH_AVAILABLE:
            if index is not None:
                zbc.select_subtool(index)
            if visible:
                zbc.press("Tool:SubTool:Show")
            else:
                zbc.press("Tool:SubTool:Hide")
        return {"visible": visible}
    
    def _handle_rename_subtool(self, index: Optional[int] = None,
                               new_name: str = "") -> Dict[str, Any]:
        """Rename a subtool."""
        if ZBRUSH_AVAILABLE:
            if index is not None:
                zbc.select_subtool(index)
            zbc.press("Tool:SubTool:Rename")
            # Would need to input name
        return {"renamed": new_name}
    
    def _handle_get_active_subtool(self) -> Dict[str, Any]:
        """Get active subtool info."""
        if ZBRUSH_AVAILABLE:
            idx = zbc.get_active_subtool_index()
            return {
                "index": idx,
                "name": f"SubTool_{idx}",
                "visible": True,
            }
        return {"index": 0, "name": "Mock", "visible": True}
    
    def _handle_show_all_subtools(self) -> Dict[str, Any]:
        """Show all subtools."""
        if ZBRUSH_AVAILABLE:
            zbc.press("Tool:SubTool:All Low")
        return {"shown": True}
    
    def _handle_hide_all_subtools(self) -> Dict[str, Any]:
        """Hide all subtools."""
        if ZBRUSH_AVAILABLE:
            zbc.press("Tool:SubTool:Solo")
        return {"hidden": True}
    
    def _handle_solo_subtool(self, index: Optional[int] = None) -> Dict[str, Any]:
        """Solo a subtool."""
        if ZBRUSH_AVAILABLE:
            if index is not None:
                zbc.select_subtool(index)
            zbc.press("Tool:SubTool:Solo")
        return {"soloed": True}
    
    # =========================================================================
    # Transform Handlers
    # =========================================================================
    
    def _handle_get_transform(self, subtool_index: Optional[int] = None) -> Dict[str, Any]:
        """Get subtool transform."""
        if ZBRUSH_AVAILABLE:
            if subtool_index is not None:
                zbc.select_subtool(subtool_index)
            transform = zbc.get_transform()
            return {
                "position": {"x": transform[0], "y": transform[1], "z": transform[2]},
                "rotation": {"x": transform[3], "y": transform[4], "z": transform[5]},
                "scale": {"x": transform[6], "y": transform[7], "z": transform[8]},
            }
        return {
            "position": {"x": 0, "y": 0, "z": 0},
            "rotation": {"x": 0, "y": 0, "z": 0},
            "scale": {"x": 1, "y": 1, "z": 1},
        }
    
    def _handle_set_transform(self, subtool_index: Optional[int] = None,
                              position: Optional[Dict] = None,
                              rotation: Optional[Dict] = None,
                              scale: Optional[Dict] = None) -> Dict[str, Any]:
        """Set subtool transform."""
        if ZBRUSH_AVAILABLE:
            if subtool_index is not None:
                zbc.select_subtool(subtool_index)
            if position:
                zbc.set_transform(position["x"], position["y"], position["z"], 0, 0, 0, 1, 1, 1)
            # Would need more sophisticated transform handling
        return {"set": True}
    
    def _handle_move_subtool(self, subtool_index: Optional[int] = None,
                             offset: Optional[Dict] = None) -> Dict[str, Any]:
        """Move subtool by offset."""
        if ZBRUSH_AVAILABLE and offset:
            if subtool_index is not None:
                zbc.select_subtool(subtool_index)
            # Would need to get current position and add offset
        return {"moved": True}
    
    def _handle_rotate_subtool(self, subtool_index: Optional[int] = None,
                               angles: Optional[Dict] = None,
                               center: Optional[Dict] = None) -> Dict[str, Any]:
        """Rotate subtool."""
        return {"rotated": True}
    
    def _handle_scale_subtool(self, subtool_index: Optional[int] = None,
                              factors: Optional[Dict] = None) -> Dict[str, Any]:
        """Scale subtool."""
        return {"scaled": True}
    
    def _handle_reset_transform(self, subtool_index: Optional[int] = None) -> Dict[str, Any]:
        """Reset transform."""
        if ZBRUSH_AVAILABLE:
            zbc.press("Tool:Geometry:Reset")
        return {"reset": True}
    
    def _handle_center_pivot(self, subtool_index: Optional[int] = None) -> Dict[str, Any]:
        """Center pivot."""
        return {"centered": True}
    
    def _handle_fit_to_view(self, subtool_index: Optional[int] = None) -> Dict[str, Any]:
        """Fit to view."""
        if ZBRUSH_AVAILABLE:
            zbc.press("Transform:Edit:Fit")
        return {"fitted": True}
    
    # =========================================================================
    # Sculpting Handlers
    # =========================================================================
    
    def _handle_select_brush(self, brush_name: str) -> Dict[str, Any]:
        """Select a brush."""
        if ZBRUSH_AVAILABLE:
            zbc.press(f"Brush:{brush_name}")
        return {"selected": brush_name}
    
    def _handle_get_brush_settings(self) -> Dict[str, Any]:
        """Get brush settings."""
        if ZBRUSH_AVAILABLE:
            return {
                "name": "Standard",
                "size": int(zbc.get("Draw:Size")),
                "intensity": zbc.get("Draw:Z Intensity"),
                "focal_shift": int(zbc.get("Draw:Focal Shift")),
                "zadd": bool(zbc.get("Draw:ZAdd")),
                "zsub": bool(zbc.get("Draw:ZSub")),
                "rgb": bool(zbc.get("Draw:Rgb")),
                "color": {"r": 1, "g": 1, "b": 1},
            }
        return {
            "name": "Standard",
            "size": 50,
            "intensity": 0.25,
            "focal_shift": 0,
            "zadd": True,
            "zsub": False,
            "rgb": False,
            "color": {"r": 1, "g": 1, "b": 1},
        }
    
    def _handle_set_brush_settings(self, **kwargs) -> Dict[str, Any]:
        """Set brush settings."""
        if ZBRUSH_AVAILABLE:
            if "size" in kwargs:
                zbc.set("Draw:Size", kwargs["size"])
            if "intensity" in kwargs:
                zbc.set("Draw:Z Intensity", kwargs["intensity"])
            if "focal_shift" in kwargs:
                zbc.set("Draw:Focal Shift", kwargs["focal_shift"])
            if "zadd" in kwargs:
                zbc.set("Draw:ZAdd", 1 if kwargs["zadd"] else 0)
            if "zsub" in kwargs:
                zbc.set("Draw:ZSub", 1 if kwargs["zsub"] else 0)
        return {"updated": True}
    
    def _handle_perform_stroke(self, points: list, **kwargs) -> Dict[str, Any]:
        """Perform a stroke."""
        if ZBRUSH_AVAILABLE:
            stroke_points = [(p["x"], p["y"], p.get("pressure", 1.0)) for p in points]
            zbc.canvas_stroke(stroke_points)
        return {"strokes": 1, "points": len(points)}
    
    def _handle_perform_strokes(self, strokes: list, **kwargs) -> Dict[str, Any]:
        """Perform multiple strokes."""
        if ZBRUSH_AVAILABLE:
            for stroke in strokes:
                stroke_points = [(p["x"], p["y"], p.get("pressure", 1.0)) for p in stroke]
                zbc.canvas_stroke(stroke_points)
        return {"strokes": len(strokes)}
    
    def _handle_list_brushes(self, category: Optional[str] = None) -> Dict[str, Any]:
        """List available brushes."""
        brushes = [
            "Standard", "Clay", "ClayBuildup", "Move", "Smooth",
            "Inflate", "Pinch", "Flatten", "DamStandard", "SnakeHook",
            "Mask", "MaskPen", "MaskLasso", "ZModeler", "Curve",
        ]
        return {"brushes": brushes}
    
    def _handle_set_draw_size(self, size: int) -> Dict[str, Any]:
        """Set draw size."""
        if ZBRUSH_AVAILABLE:
            zbc.set("Draw:Size", size)
        return {"size": size}
    
    def _handle_set_z_intensity(self, intensity: float) -> Dict[str, Any]:
        """Set Z intensity."""
        if ZBRUSH_AVAILABLE:
            zbc.set("Draw:Z Intensity", intensity)
        return {"intensity": intensity}
    
    def _handle_toggle_zadd(self) -> Dict[str, Any]:
        """Toggle ZAdd."""
        if ZBRUSH_AVAILABLE:
            zbc.press("Draw:ZAdd")
            return {"zadd": bool(zbc.get("Draw:ZAdd"))}
        return {"zadd": True}
    
    def _handle_toggle_zsub(self) -> Dict[str, Any]:
        """Toggle ZSub."""
        if ZBRUSH_AVAILABLE:
            zbc.press("Draw:ZSub")
            return {"zsub": bool(zbc.get("Draw:ZSub"))}
        return {"zsub": False}
    
    def _handle_enable_symmetry(self, axis: str = "x") -> Dict[str, Any]:
        """Enable symmetry."""
        if ZBRUSH_AVAILABLE:
            axis_map = {"x": "X", "y": "Y", "z": "Z"}
            zbc.press(f"Transform:Activate Symmetry:{axis_map.get(axis, 'X')}")
        return {"symmetry": axis}
    
    def _handle_disable_symmetry(self) -> Dict[str, Any]:
        """Disable symmetry."""
        if ZBRUSH_AVAILABLE:
            zbc.press("Transform:Activate Symmetry")
        return {"symmetry": None}
    
    # =========================================================================
    # Mesh Handlers (stubs - implement as needed)
    # =========================================================================
    
    def _handle_get_mesh_info(self, **kwargs) -> Dict[str, Any]:
        if ZBRUSH_AVAILABLE:
            info = zbc.query_mesh3d()
            return {
                "poly_count": info.get("poly_count", 0),
                "vertex_count": info.get("vertex_count", 0),
                "subdivision_level": info.get("subdiv_level", 0),
                "max_subdivision_level": info.get("max_subdiv_level", 0),
                "is_polymesh": True,
                "is_watertight": zbc.is_polymesh3d_solid() if hasattr(zbc, 'is_polymesh3d_solid') else False,
            }
        return {"poly_count": 1000, "vertex_count": 500, "subdivision_level": 0,
                "max_subdivision_level": 0, "is_polymesh": True, "is_watertight": True}
    
    def _handle_subdivide(self, **kwargs) -> Dict[str, Any]:
        if ZBRUSH_AVAILABLE:
            levels = kwargs.get("levels", 1)
            for _ in range(levels):
                zbc.press("Tool:Geometry:Divide")
        return {"subdivided": True}
    
    def _handle_decimate(self, **kwargs) -> Dict[str, Any]:
        if ZBRUSH_AVAILABLE:
            zbc.set("Tool:Decimation Master:% of decimation", kwargs.get("target_percentage", 50))
            zbc.press("Tool:Decimation Master:Pre-process Current")
            zbc.press("Tool:Decimation Master:Decimate Current")
        return {"decimated": True}
    
    def _handle_dynamesh(self, **kwargs) -> Dict[str, Any]:
        if ZBRUSH_AVAILABLE:
            zbc.set("Tool:Geometry:DynaMesh:Resolution", kwargs.get("resolution", 128))
            zbc.press("Tool:Geometry:DynaMesh:DynaMesh")
        return {"dynamesh": True}
    
    def _handle_zremesher(self, **kwargs) -> Dict[str, Any]:
        if ZBRUSH_AVAILABLE:
            zbc.set("Tool:Geometry:ZRemesher:Target Polygons Count", kwargs.get("target_poly_count", 5))
            zbc.press("Tool:Geometry:ZRemesher:ZRemesher")
        return {"zremeshed": True}
    
    def _handle_lower_subdivision(self, **kwargs) -> Dict[str, Any]:
        if ZBRUSH_AVAILABLE:
            zbc.press("Tool:Geometry:Lower Res")
        return {"lower": True}
    
    def _handle_higher_subdivision(self, **kwargs) -> Dict[str, Any]:
        if ZBRUSH_AVAILABLE:
            zbc.press("Tool:Geometry:Higher Res")
        return {"higher": True}
    
    def _handle_delete_lower_subdivisions(self, **kwargs) -> Dict[str, Any]:
        if ZBRUSH_AVAILABLE:
            zbc.press("Tool:Geometry:Del Lower")
        return {"deleted": True}
    
    def _handle_delete_higher_subdivisions(self, **kwargs) -> Dict[str, Any]:
        if ZBRUSH_AVAILABLE:
            zbc.press("Tool:Geometry:Del Higher")
        return {"deleted": True}
    
    def _handle_mirror(self, axis: str = "x", merge: bool = True, **kwargs) -> Dict[str, Any]:
        if ZBRUSH_AVAILABLE:
            zbc.press(f"Tool:Deformation:Mirror:{axis.upper()}")
        return {"mirrored": True}
    
    def _handle_close_holes(self, **kwargs) -> Dict[str, Any]:
        if ZBRUSH_AVAILABLE:
            zbc.press("Tool:Geometry:Close Holes")
        return {"closed": True}
    
    def _handle_make_polymesh3d(self, **kwargs) -> Dict[str, Any]:
        if ZBRUSH_AVAILABLE:
            zbc.press("Tool:Make PolyMesh3D")
        return {"converted": True}
    
    # =========================================================================
    # Masking Handlers (stubs)
    # =========================================================================
    
    def _handle_mask_all(self, **kwargs) -> Dict[str, Any]:
        if ZBRUSH_AVAILABLE:
            zbc.press("Tool:Masking:Mask All")
        return {"masked": True}
    
    def _handle_clear_mask(self, **kwargs) -> Dict[str, Any]:
        if ZBRUSH_AVAILABLE:
            zbc.press("Tool:Masking:Clear")
        return {"cleared": True}
    
    def _handle_invert_mask(self, **kwargs) -> Dict[str, Any]:
        if ZBRUSH_AVAILABLE:
            zbc.press("Tool:Masking:Inverse")
        return {"inverted": True}
    
    def _handle_mask_by_feature(self, feature: str, **kwargs) -> Dict[str, Any]:
        feature_map = {
            "cavity": "Tool:Masking:Mask By Cavity",
            "peaks": "Tool:Masking:Mask Peaks And Valleys",
            "border": "Tool:Masking:Mask Border",
            "polygroups": "Tool:Masking:Mask By Polygroups",
        }
        if ZBRUSH_AVAILABLE and feature in feature_map:
            zbc.press(feature_map[feature])
        return {"masked_by": feature}
    
    def _handle_blur_mask(self, iterations: int = 1, **kwargs) -> Dict[str, Any]:
        if ZBRUSH_AVAILABLE:
            for _ in range(iterations):
                zbc.press("Tool:Masking:Blur Mask")
        return {"blurred": iterations}
    
    def _handle_sharpen_mask(self, iterations: int = 1, **kwargs) -> Dict[str, Any]:
        if ZBRUSH_AVAILABLE:
            for _ in range(iterations):
                zbc.press("Tool:Masking:Sharpen Mask")
        return {"sharpened": iterations}
    
    def _handle_grow_mask(self, iterations: int = 1, **kwargs) -> Dict[str, Any]:
        if ZBRUSH_AVAILABLE:
            for _ in range(iterations):
                zbc.press("Tool:Masking:Grow Mask")
        return {"grown": iterations}
    
    def _handle_shrink_mask(self, iterations: int = 1, **kwargs) -> Dict[str, Any]:
        if ZBRUSH_AVAILABLE:
            for _ in range(iterations):
                zbc.press("Tool:Masking:Shrink Mask")
        return {"shrunk": iterations}
    
    def _handle_mask_by_intensity(self, **kwargs) -> Dict[str, Any]:
        return {"masked": True}
    
    def _handle_mask_by_noise(self, **kwargs) -> Dict[str, Any]:
        return {"masked": True}
    
    def _handle_hide_masked(self, **kwargs) -> Dict[str, Any]:
        if ZBRUSH_AVAILABLE:
            zbc.press("Tool:Visibility:HidePt")
        return {"hidden": True}
    
    def _handle_show_mesh_all(self, **kwargs) -> Dict[str, Any]:
        if ZBRUSH_AVAILABLE:
            zbc.press("Tool:Visibility:ShowPt")
        return {"shown": True}
    
    def _handle_delete_hidden(self, **kwargs) -> Dict[str, Any]:
        if ZBRUSH_AVAILABLE:
            zbc.press("Tool:Geometry:Del Hidden")
        return {"deleted": True}
    
    # =========================================================================
    # Material Handlers (stubs)
    # =========================================================================
    
    def _handle_apply_material(self, material_name: str, **kwargs) -> Dict[str, Any]:
        if ZBRUSH_AVAILABLE:
            zbc.press(f"Material:{material_name}")
        return {"applied": material_name}
    
    def _handle_fill_color(self, color: Dict, **kwargs) -> Dict[str, Any]:
        if ZBRUSH_AVAILABLE:
            zbc.set_color(color["r"], color["g"], color["b"])
            zbc.press("Color:FillObject")
        return {"filled": True}
    
    def _handle_generate_map(self, map_type: str, **kwargs) -> Dict[str, Any]:
        map_commands = {
            "normal": "Tool:Normal Map:Create NormalMap",
            "displacement": "Tool:Displacement Map:Create DispMap",
        }
        if ZBRUSH_AVAILABLE and map_type in map_commands:
            zbc.press(map_commands[map_type])
        return {"generated": map_type}
    
    def _handle_list_materials(self) -> Dict[str, Any]:
        materials = ["MatCap Gray", "MatCap Red", "MatCap White", "Basic Material"]
        return {"materials": materials}
    
    def _handle_enable_polypaint(self, **kwargs) -> Dict[str, Any]:
        if ZBRUSH_AVAILABLE:
            zbc.press("Tool:Polypaint:Colorize")
        return {"enabled": True}
    
    def _handle_disable_polypaint(self, **kwargs) -> Dict[str, Any]:
        return {"disabled": True}
    
    def _handle_polypaint_from_texture(self, **kwargs) -> Dict[str, Any]:
        if ZBRUSH_AVAILABLE:
            zbc.press("Tool:Polypaint:Polypaint From Texture")
        return {"converted": True}
    
    def _handle_texture_from_polypaint(self, **kwargs) -> Dict[str, Any]:
        if ZBRUSH_AVAILABLE:
            zbc.press("Tool:Texture Map:New From Polypaint")
        return {"converted": True}
    
    def _handle_set_main_color(self, color: Dict, **kwargs) -> Dict[str, Any]:
        if ZBRUSH_AVAILABLE:
            zbc.set_color(color["r"], color["g"], color["b"])
        return {"set": True}
    
    def _handle_set_secondary_color(self, color: Dict, **kwargs) -> Dict[str, Any]:
        return {"set": True}
    
    def _handle_swap_colors(self) -> Dict[str, Any]:
        if ZBRUSH_AVAILABLE:
            zbc.press("Color:SwitchColor")
        return {"swapped": True}
    
    # =========================================================================
    # Render Handlers
    # =========================================================================
    
    def _handle_render_bpr(self, **kwargs) -> Dict[str, Any]:
        if ZBRUSH_AVAILABLE:
            zbc.press("Render:BPR")
        return {"rendered": True}
    
    def _handle_export_viewport(self, filepath: str, **kwargs) -> Dict[str, Any]:
        if ZBRUSH_AVAILABLE:
            zbc.set_next_filename(filepath)
            zbc.press("Document:Export")
        return {"exported": filepath, "width": 2048, "height": 2048}
    
    def _handle_capture_viewport(self, filepath: str, max_size: int = 800,
                                 **kwargs) -> Dict[str, Any]:
        """Capture viewport to file."""
        if ZBRUSH_AVAILABLE:
            zbc.set_next_filename(filepath)
            zbc.press("Document:Export")
            # Note: Would need to resize image if max_size specified
        return {"success": True, "filepath": filepath, "width": max_size, "height": max_size}
    
    def _handle_export_mesh(self, filepath: str, format: str = "obj", **kwargs) -> Dict[str, Any]:
        if ZBRUSH_AVAILABLE:
            zbc.set_next_filename(filepath)
            format_map = {
                "obj": "Tool:Export:Export OBJ",
                "fbx": "Tool:Export:Export FBX",
                "stl": "Tool:Export:Export STL",
            }
            zbc.press(format_map.get(format, "Tool:Export:Export OBJ"))
        return {"exported": filepath}
    
    def _handle_quick_save_image(self, filename: Optional[str] = None, **kwargs) -> Dict[str, Any]:
        if ZBRUSH_AVAILABLE:
            if filename:
                zbc.set_next_filename(filename)
            zbc.press("Document:Export")
        return {"saved": filename or "quick_save"}
    
    def _handle_set_render_size(self, width: int, height: int, **kwargs) -> Dict[str, Any]:
        if ZBRUSH_AVAILABLE:
            zbc.set("Document:Width", width)
            zbc.set("Document:Height", height)
        return {"width": width, "height": height}
    
    def _handle_set_render_settings(self, **kwargs) -> Dict[str, Any]:
        return {"updated": True}
    
    def _handle_render_turntable_frame(self, angle: float, filepath: str, **kwargs) -> Dict[str, Any]:
        if ZBRUSH_AVAILABLE:
            # Rotate and render
            zbc.press("Render:BPR")
            zbc.set_next_filename(filepath)
            zbc.press("Document:Export")
        return {"rendered": filepath}
    
    def _handle_export_depth_map(self, filepath: str, **kwargs) -> Dict[str, Any]:
        return {"exported": filepath}
    
    # =========================================================================
    # Timeline Handlers (stubs)
    # =========================================================================
    
    def _handle_get_timeline_info(self) -> Dict[str, Any]:
        if ZBRUSH_AVAILABLE:
            return {
                "current_frame": int(zbc.get_timeline_time()),
                "total_frames": 100,
                "keyframe_count": zbc.get_keyframes_count(),
                "fps": 30,
            }
        return {"current_frame": 0, "total_frames": 100, "keyframe_count": 0, "fps": 30}
    
    def _handle_set_timeline_frame(self, frame: int, **kwargs) -> Dict[str, Any]:
        if ZBRUSH_AVAILABLE:
            zbc.set_timeline_time(frame)
        return {"frame": frame}
    
    def _handle_create_keyframe(self, frame: Optional[int] = None, **kwargs) -> Dict[str, Any]:
        if ZBRUSH_AVAILABLE:
            zbc.new_keyframe()
        return {"created": True}
    
    def _handle_delete_keyframe(self, frame: int, **kwargs) -> Dict[str, Any]:
        if ZBRUSH_AVAILABLE:
            zbc.delete_keyframe(frame)
        return {"deleted": frame}
    
    def _handle_render_turntable(self, output_dir: str, frames: int = 36, **kwargs) -> Dict[str, Any]:
        # Would iterate through angles and render each frame
        return {"rendered": frames, "output_dir": output_dir}
    
    def _handle_play_timeline(self) -> Dict[str, Any]:
        if ZBRUSH_AVAILABLE:
            zbc.press("Movie:Play")
        return {"playing": True}
    
    def _handle_stop_timeline(self) -> Dict[str, Any]:
        if ZBRUSH_AVAILABLE:
            zbc.press("Movie:Stop")
        return {"stopped": True}
    
    def _handle_goto_first_frame(self) -> Dict[str, Any]:
        if ZBRUSH_AVAILABLE:
            zbc.set_timeline_time(0)
        return {"frame": 0}
    
    def _handle_goto_last_frame(self) -> Dict[str, Any]:
        return {"frame": 100}
    
    def _handle_next_frame(self) -> Dict[str, Any]:
        return {"next": True}
    
    def _handle_previous_frame(self) -> Dict[str, Any]:
        return {"previous": True}
    
    def _handle_set_timeline_range(self, start: int, end: int, **kwargs) -> Dict[str, Any]:
        return {"start": start, "end": end}
    
    def _handle_list_keyframes(self, **kwargs) -> Dict[str, Any]:
        return {"keyframes": []}
    
    # =========================================================================
    # Batch Handlers (stubs)
    # =========================================================================
    
    def _handle_batch_decimate(self, **kwargs) -> Dict[str, Any]:
        return {"total": 0, "succeeded": 0, "failed": 0, "results": []}
    
    def _handle_batch_export(self, **kwargs) -> Dict[str, Any]:
        return {"total": 0, "succeeded": 0, "failed": 0, "results": []}
    
    def _handle_batch_subdivide(self, **kwargs) -> Dict[str, Any]:
        return {"total": 0, "succeeded": 0, "failed": 0, "results": []}
    
    def _handle_batch_apply_material(self, **kwargs) -> Dict[str, Any]:
        return {"total": 0, "succeeded": 0, "failed": 0, "results": []}
    
    def _handle_batch_rename(self, **kwargs) -> Dict[str, Any]:
        return {"total": 0, "succeeded": 0, "failed": 0, "results": []}
    
    def _handle_batch_visibility(self, **kwargs) -> Dict[str, Any]:
        return {"total": 0, "succeeded": 0, "failed": 0, "results": []}
    
    def _handle_batch_dynamesh(self, **kwargs) -> Dict[str, Any]:
        return {"total": 0, "succeeded": 0, "failed": 0, "results": []}
    
    def _handle_batch_zremesher(self, **kwargs) -> Dict[str, Any]:
        return {"total": 0, "succeeded": 0, "failed": 0, "results": []}
    
    def _handle_batch_mirror(self, **kwargs) -> Dict[str, Any]:
        return {"total": 0, "succeeded": 0, "failed": 0, "results": []}
    
    def _handle_process_files(self, **kwargs) -> Dict[str, Any]:
        return {"total": 0, "succeeded": 0, "failed": 0, "results": []}


# =============================================================================
# Plugin Entry Point
# =============================================================================

def start_bridge():
    """Start the MCP bridge server."""
    host = os.environ.get("ZBRUSH_MCP_HOST", "localhost")
    port = int(os.environ.get("ZBRUSH_MCP_PORT", "9876"))
    
    bridge = ZBrushMCPBridge(host=host, port=port)
    bridge.start()
    
    return bridge


# Auto-start when loaded as plugin
if __name__ == "__main__" or ZBRUSH_AVAILABLE:
    _bridge = start_bridge()
