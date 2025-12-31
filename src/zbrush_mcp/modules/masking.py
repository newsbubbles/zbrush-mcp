"""Masking operations module."""

from typing import Optional

from ..models import (
    BlurMaskRequest,
    ClearMaskRequest,
    GrowMaskRequest,
    InvertMaskRequest,
    MaskAllRequest,
    MaskByFeatureRequest,
    SharpenMaskRequest,
    ShrinkMaskRequest,
    ZBrushResponse,
)
from .base import BaseModule


class MaskingModule(BaseModule):
    """Handles masking operations."""
    
    async def mask_all(self, request: MaskAllRequest) -> ZBrushResponse:
        """Mask the entire mesh.
        
        Args:
            request: Mask parameters
            
        Returns:
            Response indicating success/failure
        """
        response = await self._send("mask_all", {
            "subtool_index": request.subtool_index,
            "intensity": request.intensity,
        })
        self._check_response(response, "Mask all")
        return ZBrushResponse(
            success=True,
            message="Mesh fully masked"
        )
    
    async def clear_mask(self, request: ClearMaskRequest) -> ZBrushResponse:
        """Clear all masking.
        
        Args:
            request: Clear parameters
            
        Returns:
            Response indicating success/failure
        """
        response = await self._send("clear_mask", {
            "subtool_index": request.subtool_index,
        })
        self._check_response(response, "Clear mask")
        return ZBrushResponse(
            success=True,
            message="Mask cleared"
        )
    
    async def invert_mask(self, request: InvertMaskRequest) -> ZBrushResponse:
        """Invert the current mask.
        
        Args:
            request: Invert parameters
            
        Returns:
            Response indicating success/failure
        """
        response = await self._send("invert_mask", {
            "subtool_index": request.subtool_index,
        })
        self._check_response(response, "Invert mask")
        return ZBrushResponse(
            success=True,
            message="Mask inverted"
        )
    
    async def mask_by_feature(self, request: MaskByFeatureRequest) -> ZBrushResponse:
        """Mask by geometric feature.
        
        Args:
            request: Feature mask parameters
            
        Returns:
            Response indicating success/failure
        """
        response = await self._send("mask_by_feature", {
            "subtool_index": request.subtool_index,
            "feature": request.feature,
            "intensity": request.intensity,
        })
        self._check_response(response, "Mask by feature")
        return ZBrushResponse(
            success=True,
            message=f"Masked by {request.feature}"
        )
    
    async def blur_mask(self, request: BlurMaskRequest) -> ZBrushResponse:
        """Blur/soften the mask.
        
        Args:
            request: Blur parameters
            
        Returns:
            Response indicating success/failure
        """
        response = await self._send("blur_mask", {
            "subtool_index": request.subtool_index,
            "iterations": request.iterations,
        })
        self._check_response(response, "Blur mask")
        return ZBrushResponse(
            success=True,
            message=f"Mask blurred ({request.iterations} iterations)"
        )
    
    async def sharpen_mask(self, request: SharpenMaskRequest) -> ZBrushResponse:
        """Sharpen the mask.
        
        Args:
            request: Sharpen parameters
            
        Returns:
            Response indicating success/failure
        """
        response = await self._send("sharpen_mask", {
            "subtool_index": request.subtool_index,
            "iterations": request.iterations,
        })
        self._check_response(response, "Sharpen mask")
        return ZBrushResponse(
            success=True,
            message=f"Mask sharpened ({request.iterations} iterations)"
        )
    
    async def grow_mask(self, request: GrowMaskRequest) -> ZBrushResponse:
        """Grow/expand the mask.
        
        Args:
            request: Grow parameters
            
        Returns:
            Response indicating success/failure
        """
        response = await self._send("grow_mask", {
            "subtool_index": request.subtool_index,
            "iterations": request.iterations,
        })
        self._check_response(response, "Grow mask")
        return ZBrushResponse(
            success=True,
            message=f"Mask grown ({request.iterations} iterations)"
        )
    
    async def shrink_mask(self, request: ShrinkMaskRequest) -> ZBrushResponse:
        """Shrink/contract the mask.
        
        Args:
            request: Shrink parameters
            
        Returns:
            Response indicating success/failure
        """
        response = await self._send("shrink_mask", {
            "subtool_index": request.subtool_index,
            "iterations": request.iterations,
        })
        self._check_response(response, "Shrink mask")
        return ZBrushResponse(
            success=True,
            message=f"Mask shrunk ({request.iterations} iterations)"
        )
    
    async def mask_by_intensity(self, threshold: float = 0.5, subtool_index: Optional[int] = None) -> ZBrushResponse:
        """Mask by polypaint intensity.
        
        Args:
            threshold: Intensity threshold (0-1)
            subtool_index: Subtool to mask (None=current)
            
        Returns:
            Response indicating success/failure
        """
        response = await self._send("mask_by_intensity", {
            "subtool_index": subtool_index,
            "threshold": threshold,
        })
        self._check_response(response, "Mask by intensity")
        return ZBrushResponse(
            success=True,
            message=f"Masked by intensity (threshold: {threshold})"
        )
    
    async def mask_by_noise(self, scale: float = 1.0, strength: float = 1.0, subtool_index: Optional[int] = None) -> ZBrushResponse:
        """Apply noise-based mask.
        
        Args:
            scale: Noise scale
            strength: Mask strength
            subtool_index: Subtool to mask (None=current)
            
        Returns:
            Response indicating success/failure
        """
        response = await self._send("mask_by_noise", {
            "subtool_index": subtool_index,
            "scale": scale,
            "strength": strength,
        })
        self._check_response(response, "Mask by noise")
        return ZBrushResponse(
            success=True,
            message="Noise mask applied"
        )
    
    async def hide_masked(self, subtool_index: Optional[int] = None) -> ZBrushResponse:
        """Hide masked portions of the mesh.
        
        Args:
            subtool_index: Subtool to modify (None=current)
            
        Returns:
            Response indicating success/failure
        """
        response = await self._send("hide_masked", {
            "subtool_index": subtool_index,
        })
        self._check_response(response, "Hide masked")
        return ZBrushResponse(
            success=True,
            message="Masked areas hidden"
        )
    
    async def show_all(self, subtool_index: Optional[int] = None) -> ZBrushResponse:
        """Show all hidden portions of the mesh.
        
        Args:
            subtool_index: Subtool to modify (None=current)
            
        Returns:
            Response indicating success/failure
        """
        response = await self._send("show_mesh_all", {
            "subtool_index": subtool_index,
        })
        self._check_response(response, "Show all")
        return ZBrushResponse(
            success=True,
            message="All mesh shown"
        )
    
    async def delete_hidden(self, subtool_index: Optional[int] = None) -> ZBrushResponse:
        """Delete hidden portions of the mesh.
        
        Args:
            subtool_index: Subtool to modify (None=current)
            
        Returns:
            Response indicating success/failure
        """
        response = await self._send("delete_hidden", {
            "subtool_index": subtool_index,
        })
        self._check_response(response, "Delete hidden")
        return ZBrushResponse(
            success=True,
            message="Hidden geometry deleted"
        )
