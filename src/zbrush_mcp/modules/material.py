"""Material and texture operations module."""

from typing import List, Optional

from ..models import (
    ApplyMaterialRequest,
    Color,
    FillColorRequest,
    GenerateMapRequest,
    GenerateMapResponse,
    MapType,
    ZBrushResponse,
)
from .base import BaseModule


class MaterialModule(BaseModule):
    """Handles material and texture operations."""
    
    async def apply_material(self, request: ApplyMaterialRequest) -> ZBrushResponse:
        """Apply a material to a subtool.
        
        Args:
            request: Material application parameters
            
        Returns:
            Response indicating success/failure
        """
        response = await self._send("apply_material", {
            "material_name": request.material_name,
            "subtool_index": request.subtool_index,
        })
        result = self._check_response(response, "Apply material")
        return ZBrushResponse(
            success=True,
            message=f"Applied material: {request.material_name}",
            data=result
        )
    
    async def fill_color(self, request: FillColorRequest) -> ZBrushResponse:
        """Fill with polypaint color.
        
        Args:
            request: Fill parameters
            
        Returns:
            Response indicating success/failure
        """
        response = await self._send("fill_color", {
            "color": {
                "r": request.color.r,
                "g": request.color.g,
                "b": request.color.b,
            },
            "subtool_index": request.subtool_index,
            "fill_mode": request.fill_mode,
        })
        result = self._check_response(response, "Fill color")
        return ZBrushResponse(
            success=True,
            message="Color filled",
            data=result
        )
    
    async def generate_map(self, request: GenerateMapRequest) -> GenerateMapResponse:
        """Generate a texture map.
        
        Args:
            request: Map generation parameters
            
        Returns:
            Map generation result
        """
        response = await self._send("generate_map", {
            "map_type": request.map_type.value,
            "subtool_index": request.subtool_index,
            "resolution": request.resolution,
            "filepath": request.filepath,
        })
        result = self._check_response(response, "Generate map")
        return GenerateMapResponse(
            success=True,
            map_type=request.map_type,
            filepath=result.get("filepath"),
            resolution=request.resolution,
        )
    
    async def list_materials(self) -> List[str]:
        """List available materials.
        
        Returns:
            List of material names
        """
        response = await self._send("list_materials")
        result = self._check_response(response, "List materials")
        return result.get("materials", [])
    
    async def enable_polypaint(self, subtool_index: Optional[int] = None) -> ZBrushResponse:
        """Enable polypaint on a subtool.
        
        Args:
            subtool_index: Subtool to enable polypaint on (None=current)
            
        Returns:
            Response indicating success/failure
        """
        response = await self._send("enable_polypaint", {
            "subtool_index": subtool_index,
        })
        self._check_response(response, "Enable polypaint")
        return ZBrushResponse(
            success=True,
            message="Polypaint enabled"
        )
    
    async def disable_polypaint(self, subtool_index: Optional[int] = None) -> ZBrushResponse:
        """Disable polypaint on a subtool.
        
        Args:
            subtool_index: Subtool to disable polypaint on (None=current)
            
        Returns:
            Response indicating success/failure
        """
        response = await self._send("disable_polypaint", {
            "subtool_index": subtool_index,
        })
        self._check_response(response, "Disable polypaint")
        return ZBrushResponse(
            success=True,
            message="Polypaint disabled"
        )
    
    async def polypaint_from_texture(self, subtool_index: Optional[int] = None) -> ZBrushResponse:
        """Convert texture to polypaint.
        
        Args:
            subtool_index: Subtool to convert (None=current)
            
        Returns:
            Response indicating success/failure
        """
        response = await self._send("polypaint_from_texture", {
            "subtool_index": subtool_index,
        })
        self._check_response(response, "Polypaint from texture")
        return ZBrushResponse(
            success=True,
            message="Texture converted to polypaint"
        )
    
    async def texture_from_polypaint(
        self, 
        resolution: int = 2048, 
        subtool_index: Optional[int] = None
    ) -> ZBrushResponse:
        """Convert polypaint to texture.
        
        Args:
            resolution: Texture resolution
            subtool_index: Subtool to convert (None=current)
            
        Returns:
            Response indicating success/failure
        """
        response = await self._send("texture_from_polypaint", {
            "subtool_index": subtool_index,
            "resolution": resolution,
        })
        self._check_response(response, "Texture from polypaint")
        return ZBrushResponse(
            success=True,
            message=f"Polypaint converted to {resolution}x{resolution} texture"
        )
    
    async def set_main_color(self, color: Color) -> ZBrushResponse:
        """Set the main/primary color.
        
        Args:
            color: Color to set
            
        Returns:
            Response indicating success/failure
        """
        response = await self._send("set_main_color", {
            "color": {
                "r": color.r,
                "g": color.g,
                "b": color.b,
            },
        })
        self._check_response(response, "Set main color")
        return ZBrushResponse(
            success=True,
            message="Main color set"
        )
    
    async def set_secondary_color(self, color: Color) -> ZBrushResponse:
        """Set the secondary color.
        
        Args:
            color: Color to set
            
        Returns:
            Response indicating success/failure
        """
        response = await self._send("set_secondary_color", {
            "color": {
                "r": color.r,
                "g": color.g,
                "b": color.b,
            },
        })
        self._check_response(response, "Set secondary color")
        return ZBrushResponse(
            success=True,
            message="Secondary color set"
        )
    
    async def swap_colors(self) -> ZBrushResponse:
        """Swap main and secondary colors.
        
        Returns:
            Response indicating success/failure
        """
        response = await self._send("swap_colors")
        self._check_response(response, "Swap colors")
        return ZBrushResponse(
            success=True,
            message="Colors swapped"
        )
