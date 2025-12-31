"""Transform operations module."""

from typing import Optional

from ..models import (
    GetTransformRequest,
    MoveRequest,
    RotateRequest,
    ScaleRequest,
    SetTransformRequest,
    TransformInfo,
    Vector3,
    ZBrushResponse,
)
from .base import BaseModule


class TransformModule(BaseModule):
    """Handles transform operations on subtools."""
    
    async def get_transform(self, request: GetTransformRequest) -> TransformInfo:
        """Get the current transform of a subtool.
        
        Args:
            request: Request parameters
            
        Returns:
            Current transform information
        """
        response = await self._send("get_transform", {
            "subtool_index": request.subtool_index,
        })
        result = self._check_response(response, "Get transform")
        
        return TransformInfo(
            position=Vector3(
                x=result.get("position", {}).get("x", 0),
                y=result.get("position", {}).get("y", 0),
                z=result.get("position", {}).get("z", 0),
            ),
            rotation=Vector3(
                x=result.get("rotation", {}).get("x", 0),
                y=result.get("rotation", {}).get("y", 0),
                z=result.get("rotation", {}).get("z", 0),
            ),
            scale=Vector3(
                x=result.get("scale", {}).get("x", 1),
                y=result.get("scale", {}).get("y", 1),
                z=result.get("scale", {}).get("z", 1),
            ),
        )
    
    async def set_transform(self, request: SetTransformRequest) -> ZBrushResponse:
        """Set the transform of a subtool.
        
        Args:
            request: Transform parameters
            
        Returns:
            Response indicating success/failure
        """
        params = {"subtool_index": request.subtool_index}
        
        if request.position:
            params["position"] = {
                "x": request.position.x,
                "y": request.position.y,
                "z": request.position.z,
            }
        if request.rotation:
            params["rotation"] = {
                "x": request.rotation.x,
                "y": request.rotation.y,
                "z": request.rotation.z,
            }
        if request.scale:
            params["scale"] = {
                "x": request.scale.x,
                "y": request.scale.y,
                "z": request.scale.z,
            }
        
        response = await self._send("set_transform", params)
        result = self._check_response(response, "Set transform")
        return ZBrushResponse(
            success=True,
            message="Transform updated",
            data=result
        )
    
    async def move(self, request: MoveRequest) -> ZBrushResponse:
        """Move a subtool by an offset.
        
        Args:
            request: Move parameters
            
        Returns:
            Response indicating success/failure
        """
        response = await self._send("move_subtool", {
            "subtool_index": request.subtool_index,
            "offset": {
                "x": request.offset.x,
                "y": request.offset.y,
                "z": request.offset.z,
            },
        })
        result = self._check_response(response, "Move subtool")
        return ZBrushResponse(
            success=True,
            message=f"Moved by ({request.offset.x}, {request.offset.y}, {request.offset.z})",
            data=result
        )
    
    async def rotate(self, request: RotateRequest) -> ZBrushResponse:
        """Rotate a subtool.
        
        Args:
            request: Rotation parameters
            
        Returns:
            Response indicating success/failure
        """
        params = {
            "subtool_index": request.subtool_index,
            "angles": {
                "x": request.angles.x,
                "y": request.angles.y,
                "z": request.angles.z,
            },
        }
        if request.center:
            params["center"] = {
                "x": request.center.x,
                "y": request.center.y,
                "z": request.center.z,
            }
        
        response = await self._send("rotate_subtool", params)
        result = self._check_response(response, "Rotate subtool")
        return ZBrushResponse(
            success=True,
            message=f"Rotated by ({request.angles.x}, {request.angles.y}, {request.angles.z}) degrees",
            data=result
        )
    
    async def scale(self, request: ScaleRequest) -> ZBrushResponse:
        """Scale a subtool.
        
        Args:
            request: Scale parameters
            
        Returns:
            Response indicating success/failure
        """
        factors = request.factors
        if request.uniform:
            factors = Vector3(x=factors.x, y=factors.x, z=factors.x)
        
        response = await self._send("scale_subtool", {
            "subtool_index": request.subtool_index,
            "factors": {
                "x": factors.x,
                "y": factors.y,
                "z": factors.z,
            },
        })
        result = self._check_response(response, "Scale subtool")
        return ZBrushResponse(
            success=True,
            message=f"Scaled by ({factors.x}, {factors.y}, {factors.z})",
            data=result
        )
    
    async def reset_transform(self, subtool_index: Optional[int] = None) -> ZBrushResponse:
        """Reset transform to identity.
        
        Args:
            subtool_index: Subtool to reset (None=current)
            
        Returns:
            Response indicating success/failure
        """
        response = await self._send("reset_transform", {
            "subtool_index": subtool_index,
        })
        self._check_response(response, "Reset transform")
        return ZBrushResponse(
            success=True,
            message="Transform reset"
        )
    
    async def center_pivot(self, subtool_index: Optional[int] = None) -> ZBrushResponse:
        """Center the pivot point of a subtool.
        
        Args:
            subtool_index: Subtool to center (None=current)
            
        Returns:
            Response indicating success/failure
        """
        response = await self._send("center_pivot", {
            "subtool_index": subtool_index,
        })
        self._check_response(response, "Center pivot")
        return ZBrushResponse(
            success=True,
            message="Pivot centered"
        )
    
    async def fit_to_view(self, subtool_index: Optional[int] = None) -> ZBrushResponse:
        """Fit subtool to view (frame it).
        
        Args:
            subtool_index: Subtool to frame (None=current)
            
        Returns:
            Response indicating success/failure
        """
        response = await self._send("fit_to_view", {
            "subtool_index": subtool_index,
        })
        self._check_response(response, "Fit to view")
        return ZBrushResponse(
            success=True,
            message="Fitted to view"
        )
