"""Subtool management module."""

from typing import List, Optional

from ..models import (
    CreateSubtoolRequest,
    DeleteSubtoolRequest,
    DuplicateSubtoolRequest,
    ListSubtoolsRequest,
    ListSubtoolsResponse,
    RenameSubtoolRequest,
    SelectSubtoolRequest,
    SubtoolInfo,
    SubtoolVisibilityRequest,
    ZBrushResponse,
)
from .base import BaseModule


class SubtoolModule(BaseModule):
    """Handles subtool management operations."""
    
    async def list_subtools(self, request: ListSubtoolsRequest) -> ListSubtoolsResponse:
        """List all subtools in the current tool.
        
        Args:
            request: List parameters
            
        Returns:
            List of subtools with metadata
        """
        response = await self._send("list_subtools", {
            "include_hidden": request.include_hidden,
            "include_poly_count": request.include_poly_count,
        })
        result = self._check_response(response, "List subtools")
        
        subtools = [
            SubtoolInfo(
                index=st.get("index", i),
                name=st.get("name", f"Subtool_{i}"),
                visible=st.get("visible", True),
                poly_count=st.get("poly_count"),
                subdivision_level=st.get("subdivision_level"),
            )
            for i, st in enumerate(result.get("subtools", []))
        ]
        
        return ListSubtoolsResponse(
            subtools=subtools,
            active_index=result.get("active_index", 0),
            total_count=len(subtools),
        )
    
    async def select_subtool(self, request: SelectSubtoolRequest) -> ZBrushResponse:
        """Select a subtool by index or name.
        
        Args:
            request: Selection parameters
            
        Returns:
            Response indicating success/failure
        """
        params = {}
        if request.index is not None:
            params["index"] = request.index
        if request.name is not None:
            params["name"] = request.name
        
        response = await self._send("select_subtool", params)
        result = self._check_response(response, "Select subtool")
        return ZBrushResponse(
            success=True,
            message=f"Selected subtool",
            data=result
        )
    
    async def create_subtool(self, request: CreateSubtoolRequest) -> ZBrushResponse:
        """Create a new subtool from a primitive.
        
        Args:
            request: Creation parameters
            
        Returns:
            Response with new subtool info
        """
        response = await self._send("create_subtool", {
            "primitive": request.primitive,
            "name": request.name,
            "append": request.append,
        })
        result = self._check_response(response, "Create subtool")
        return ZBrushResponse(
            success=True,
            message=f"Created subtool: {request.primitive}",
            data=result
        )
    
    async def duplicate_subtool(self, request: DuplicateSubtoolRequest) -> ZBrushResponse:
        """Duplicate an existing subtool.
        
        Args:
            request: Duplication parameters
            
        Returns:
            Response with new subtool info
        """
        response = await self._send("duplicate_subtool", {
            "source_index": request.source_index,
            "new_name": request.new_name,
        })
        result = self._check_response(response, "Duplicate subtool")
        return ZBrushResponse(
            success=True,
            message="Subtool duplicated",
            data=result
        )
    
    async def delete_subtool(self, request: DeleteSubtoolRequest) -> ZBrushResponse:
        """Delete a subtool.
        
        Args:
            request: Deletion parameters
            
        Returns:
            Response indicating success/failure
        """
        response = await self._send("delete_subtool", {
            "index": request.index,
            "confirm": request.confirm,
        })
        result = self._check_response(response, "Delete subtool")
        return ZBrushResponse(
            success=True,
            message="Subtool deleted",
            data=result
        )
    
    async def set_visibility(self, request: SubtoolVisibilityRequest) -> ZBrushResponse:
        """Show or hide a subtool.
        
        Args:
            request: Visibility parameters
            
        Returns:
            Response indicating success/failure
        """
        response = await self._send("set_subtool_visibility", {
            "index": request.index,
            "visible": request.visible,
        })
        result = self._check_response(response, "Set visibility")
        return ZBrushResponse(
            success=True,
            message=f"Subtool {'shown' if request.visible else 'hidden'}",
            data=result
        )
    
    async def rename_subtool(self, request: RenameSubtoolRequest) -> ZBrushResponse:
        """Rename a subtool.
        
        Args:
            request: Rename parameters
            
        Returns:
            Response indicating success/failure
        """
        response = await self._send("rename_subtool", {
            "index": request.index,
            "new_name": request.new_name,
        })
        result = self._check_response(response, "Rename subtool")
        return ZBrushResponse(
            success=True,
            message=f"Subtool renamed to: {request.new_name}",
            data=result
        )
    
    async def get_active_subtool(self) -> SubtoolInfo:
        """Get information about the currently active subtool.
        
        Returns:
            Active subtool information
        """
        response = await self._send("get_active_subtool")
        result = self._check_response(response, "Get active subtool")
        return SubtoolInfo(
            index=result.get("index", 0),
            name=result.get("name", "Unknown"),
            visible=result.get("visible", True),
            poly_count=result.get("poly_count"),
            subdivision_level=result.get("subdivision_level"),
        )
    
    async def show_all(self) -> ZBrushResponse:
        """Show all subtools.
        
        Returns:
            Response indicating success/failure
        """
        response = await self._send("show_all_subtools")
        self._check_response(response, "Show all subtools")
        return ZBrushResponse(
            success=True,
            message="All subtools shown"
        )
    
    async def hide_all(self) -> ZBrushResponse:
        """Hide all subtools except current.
        
        Returns:
            Response indicating success/failure
        """
        response = await self._send("hide_all_subtools")
        self._check_response(response, "Hide all subtools")
        return ZBrushResponse(
            success=True,
            message="All subtools hidden"
        )
    
    async def solo(self, index: Optional[int] = None) -> ZBrushResponse:
        """Solo a subtool (hide all others).
        
        Args:
            index: Subtool index to solo (None=current)
            
        Returns:
            Response indicating success/failure
        """
        response = await self._send("solo_subtool", {"index": index})
        self._check_response(response, "Solo subtool")
        return ZBrushResponse(
            success=True,
            message="Subtool soloed"
        )
