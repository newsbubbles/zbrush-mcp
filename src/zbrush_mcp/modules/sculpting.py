"""Sculpting operations module."""

from typing import List, Optional

from ..models import (
    BrushSettings,
    BrushSettingsRequest,
    Color,
    PerformStrokeRequest,
    PerformStrokesRequest,
    SelectBrushRequest,
    StrokePoint,
    ZBrushResponse,
)
from .base import BaseModule


class SculptingModule(BaseModule):
    """Handles sculpting and brush operations."""
    
    async def select_brush(self, request: SelectBrushRequest) -> ZBrushResponse:
        """Select a sculpting brush.
        
        Args:
            request: Brush selection parameters
            
        Returns:
            Response indicating success/failure
        """
        response = await self._send("select_brush", {
            "brush_name": request.brush_name,
        })
        result = self._check_response(response, "Select brush")
        return ZBrushResponse(
            success=True,
            message=f"Selected brush: {request.brush_name}",
            data=result
        )
    
    async def get_brush_settings(self) -> BrushSettings:
        """Get current brush settings.
        
        Returns:
            Current brush settings
        """
        response = await self._send("get_brush_settings")
        result = self._check_response(response, "Get brush settings")
        
        return BrushSettings(
            name=result.get("name", "Unknown"),
            size=result.get("size", 50),
            intensity=result.get("intensity", 0.25),
            focal_shift=result.get("focal_shift", 0),
            zadd=result.get("zadd", True),
            zsub=result.get("zsub", False),
            rgb=result.get("rgb", False),
            color=Color(
                r=result.get("color", {}).get("r", 1.0),
                g=result.get("color", {}).get("g", 1.0),
                b=result.get("color", {}).get("b", 1.0),
            ),
        )
    
    async def set_brush_settings(self, request: BrushSettingsRequest) -> ZBrushResponse:
        """Modify brush settings.
        
        Args:
            request: Settings to modify
            
        Returns:
            Response indicating success/failure
        """
        params = {}
        if request.size is not None:
            params["size"] = request.size
        if request.intensity is not None:
            params["intensity"] = request.intensity
        if request.focal_shift is not None:
            params["focal_shift"] = request.focal_shift
        if request.zadd is not None:
            params["zadd"] = request.zadd
        if request.zsub is not None:
            params["zsub"] = request.zsub
        if request.rgb is not None:
            params["rgb"] = request.rgb
        if request.color is not None:
            params["color"] = {
                "r": request.color.r,
                "g": request.color.g,
                "b": request.color.b,
            }
        
        response = await self._send("set_brush_settings", params)
        result = self._check_response(response, "Set brush settings")
        return ZBrushResponse(
            success=True,
            message="Brush settings updated",
            data=result
        )
    
    async def perform_stroke(self, request: PerformStrokeRequest) -> ZBrushResponse:
        """Perform a single sculpting stroke.
        
        Args:
            request: Stroke parameters
            
        Returns:
            Response indicating success/failure
        """
        points = [
            {"x": p.x, "y": p.y, "pressure": p.pressure}
            for p in request.points
        ]
        
        params = {"points": points}
        if request.brush_name:
            params["brush_name"] = request.brush_name
        if request.brush_size is not None:
            params["brush_size"] = request.brush_size
        if request.brush_intensity is not None:
            params["brush_intensity"] = request.brush_intensity
        
        response = await self._send("perform_stroke", params)
        result = self._check_response(response, "Perform stroke")
        return ZBrushResponse(
            success=True,
            message=f"Stroke performed with {len(points)} points",
            data=result
        )
    
    async def perform_strokes(self, request: PerformStrokesRequest) -> ZBrushResponse:
        """Perform multiple sculpting strokes.
        
        Args:
            request: Multiple strokes parameters
            
        Returns:
            Response indicating success/failure
        """
        strokes = [
            [{"x": p.x, "y": p.y, "pressure": p.pressure} for p in stroke]
            for stroke in request.strokes
        ]
        
        params = {"strokes": strokes}
        if request.brush_name:
            params["brush_name"] = request.brush_name
        
        response = await self._send("perform_strokes", params)
        result = self._check_response(response, "Perform strokes")
        return ZBrushResponse(
            success=True,
            message=f"Performed {len(strokes)} strokes",
            data=result
        )
    
    async def list_brushes(self, category: Optional[str] = None) -> List[str]:
        """List available brushes.
        
        Args:
            category: Optional category filter (sculpt, paint, etc.)
            
        Returns:
            List of brush names
        """
        response = await self._send("list_brushes", {
            "category": category,
        })
        result = self._check_response(response, "List brushes")
        return result.get("brushes", [])
    
    async def set_draw_size(self, size: int) -> ZBrushResponse:
        """Set the draw/brush size.
        
        Args:
            size: New brush size (1-500)
            
        Returns:
            Response indicating success/failure
        """
        response = await self._send("set_draw_size", {"size": size})
        self._check_response(response, "Set draw size")
        return ZBrushResponse(
            success=True,
            message=f"Draw size set to {size}"
        )
    
    async def set_z_intensity(self, intensity: float) -> ZBrushResponse:
        """Set the Z intensity.
        
        Args:
            intensity: New intensity (0.0-1.0)
            
        Returns:
            Response indicating success/failure
        """
        response = await self._send("set_z_intensity", {"intensity": intensity})
        self._check_response(response, "Set Z intensity")
        return ZBrushResponse(
            success=True,
            message=f"Z intensity set to {intensity}"
        )
    
    async def toggle_zadd(self) -> ZBrushResponse:
        """Toggle ZAdd mode.
        
        Returns:
            Response indicating new state
        """
        response = await self._send("toggle_zadd")
        result = self._check_response(response, "Toggle ZAdd")
        return ZBrushResponse(
            success=True,
            message=f"ZAdd: {result.get('zadd', 'unknown')}",
            data=result
        )
    
    async def toggle_zsub(self) -> ZBrushResponse:
        """Toggle ZSub mode.
        
        Returns:
            Response indicating new state
        """
        response = await self._send("toggle_zsub")
        result = self._check_response(response, "Toggle ZSub")
        return ZBrushResponse(
            success=True,
            message=f"ZSub: {result.get('zsub', 'unknown')}",
            data=result
        )
    
    async def enable_symmetry(self, axis: str = "x") -> ZBrushResponse:
        """Enable symmetry on an axis.
        
        Args:
            axis: Axis for symmetry (x, y, z)
            
        Returns:
            Response indicating success/failure
        """
        response = await self._send("enable_symmetry", {"axis": axis})
        self._check_response(response, "Enable symmetry")
        return ZBrushResponse(
            success=True,
            message=f"Symmetry enabled on {axis.upper()} axis"
        )
    
    async def disable_symmetry(self) -> ZBrushResponse:
        """Disable symmetry.
        
        Returns:
            Response indicating success/failure
        """
        response = await self._send("disable_symmetry")
        self._check_response(response, "Disable symmetry")
        return ZBrushResponse(
            success=True,
            message="Symmetry disabled"
        )
