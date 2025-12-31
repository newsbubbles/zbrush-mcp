"""Scene and project management module."""

from typing import Optional

from ..models import (
    DocumentInfo,
    DocumentSettingsRequest,
    LoadProjectRequest,
    NewDocumentRequest,
    SaveProjectRequest,
    ZBrushResponse,
)
from .base import BaseModule


class SceneModule(BaseModule):
    """Handles scene and project management operations."""
    
    async def new_document(self, request: NewDocumentRequest) -> ZBrushResponse:
        """Create a new ZBrush document.
        
        Args:
            request: Document creation parameters
            
        Returns:
            Response indicating success/failure
        """
        response = await self._send("new_document", {
            "width": request.width,
            "height": request.height,
            "clear_existing": request.clear_existing,
        })
        result = self._check_response(response, "New document")
        return ZBrushResponse(
            success=True,
            message="Document created successfully",
            data=result
        )
    
    async def load_project(self, request: LoadProjectRequest) -> ZBrushResponse:
        """Load a ZBrush project file.
        
        Args:
            request: Project load parameters
            
        Returns:
            Response indicating success/failure
        """
        response = await self._send("load_project", {
            "filepath": request.filepath,
        })
        result = self._check_response(response, "Load project")
        return ZBrushResponse(
            success=True,
            message=f"Project loaded: {request.filepath}",
            data=result
        )
    
    async def save_project(self, request: SaveProjectRequest) -> ZBrushResponse:
        """Save the current project.
        
        Args:
            request: Project save parameters
            
        Returns:
            Response indicating success/failure
        """
        response = await self._send("save_project", {
            "filepath": request.filepath,
            "save_as": request.save_as,
        })
        result = self._check_response(response, "Save project")
        return ZBrushResponse(
            success=True,
            message="Project saved successfully",
            data=result
        )
    
    async def get_document_info(self) -> DocumentInfo:
        """Get information about the current document.
        
        Returns:
            Document information
        """
        response = await self._send("get_document_info")
        result = self._check_response(response, "Get document info")
        return DocumentInfo(
            width=result.get("width", 0),
            height=result.get("height", 0),
            filepath=result.get("filepath"),
            modified=result.get("modified", False),
        )
    
    async def set_document_settings(self, request: DocumentSettingsRequest) -> ZBrushResponse:
        """Modify document settings.
        
        Args:
            request: Settings to modify
            
        Returns:
            Response indicating success/failure
        """
        params = {}
        if request.background_color:
            params["background_color"] = {
                "r": request.background_color.r,
                "g": request.background_color.g,
                "b": request.background_color.b,
            }
        if request.border_color:
            params["border_color"] = {
                "r": request.border_color.r,
                "g": request.border_color.g,
                "b": request.border_color.b,
            }
        if request.width:
            params["width"] = request.width
        if request.height:
            params["height"] = request.height
        
        response = await self._send("set_document_settings", params)
        result = self._check_response(response, "Set document settings")
        return ZBrushResponse(
            success=True,
            message="Document settings updated",
            data=result
        )
    
    async def clear_canvas(self) -> ZBrushResponse:
        """Clear the canvas/document.
        
        Returns:
            Response indicating success/failure
        """
        response = await self._send("clear_canvas")
        self._check_response(response, "Clear canvas")
        return ZBrushResponse(
            success=True,
            message="Canvas cleared"
        )
