"""Mesh operations module."""

from typing import Optional

from ..models import (
    DecimateRequest,
    DynameshRequest,
    GetMeshInfoRequest,
    MeshInfo,
    SubdivideRequest,
    ZBrushResponse,
    ZRemesherRequest,
)
from .base import BaseModule


class MeshModule(BaseModule):
    """Handles mesh geometry operations."""
    
    async def get_mesh_info(self, request: GetMeshInfoRequest) -> MeshInfo:
        """Get information about mesh geometry.
        
        Args:
            request: Info request parameters
            
        Returns:
            Mesh information
        """
        response = await self._send("get_mesh_info", {
            "subtool_index": request.subtool_index,
            "include_geometry_stats": request.include_geometry_stats,
        })
        result = self._check_response(response, "Get mesh info")
        
        return MeshInfo(
            poly_count=result.get("poly_count", 0),
            vertex_count=result.get("vertex_count", 0),
            subdivision_level=result.get("subdivision_level", 0),
            max_subdivision_level=result.get("max_subdivision_level", 0),
            is_polymesh=result.get("is_polymesh", True),
            is_watertight=result.get("is_watertight", False),
            surface_area=result.get("surface_area"),
            volume=result.get("volume"),
        )
    
    async def subdivide(self, request: SubdivideRequest) -> ZBrushResponse:
        """Subdivide the mesh.
        
        Args:
            request: Subdivision parameters
            
        Returns:
            Response indicating success/failure
        """
        response = await self._send("subdivide", {
            "subtool_index": request.subtool_index,
            "levels": request.levels,
            "smooth": request.smooth,
        })
        result = self._check_response(response, "Subdivide")
        return ZBrushResponse(
            success=True,
            message=f"Added {request.levels} subdivision level(s)",
            data=result
        )
    
    async def decimate(self, request: DecimateRequest) -> ZBrushResponse:
        """Decimate/reduce the mesh.
        
        Args:
            request: Decimation parameters
            
        Returns:
            Response indicating success/failure
        """
        response = await self._send("decimate", {
            "subtool_index": request.subtool_index,
            "target_percentage": request.target_percentage,
            "keep_uvs": request.keep_uvs,
        })
        result = self._check_response(response, "Decimate")
        return ZBrushResponse(
            success=True,
            message=f"Decimated to {request.target_percentage}%",
            data=result
        )
    
    async def dynamesh(self, request: DynameshRequest) -> ZBrushResponse:
        """Apply Dynamesh to the mesh.
        
        Args:
            request: Dynamesh parameters
            
        Returns:
            Response indicating success/failure
        """
        response = await self._send("dynamesh", {
            "subtool_index": request.subtool_index,
            "resolution": request.resolution,
            "blur": request.blur,
            "project": request.project,
        })
        result = self._check_response(response, "Dynamesh")
        return ZBrushResponse(
            success=True,
            message=f"Dynamesh applied at resolution {request.resolution}",
            data=result
        )
    
    async def zremesher(self, request: ZRemesherRequest) -> ZBrushResponse:
        """Apply ZRemesher to the mesh.
        
        Args:
            request: ZRemesher parameters
            
        Returns:
            Response indicating success/failure
        """
        response = await self._send("zremesher", {
            "subtool_index": request.subtool_index,
            "target_poly_count": request.target_poly_count,
            "adaptive": request.adaptive,
            "keep_groups": request.keep_groups,
            "keep_creases": request.keep_creases,
        })
        result = self._check_response(response, "ZRemesher")
        return ZBrushResponse(
            success=True,
            message=f"ZRemesher applied, target: {request.target_poly_count}k polys",
            data=result
        )
    
    async def lower_subdivision(self, subtool_index: Optional[int] = None) -> ZBrushResponse:
        """Go to lower subdivision level.
        
        Args:
            subtool_index: Subtool to modify (None=current)
            
        Returns:
            Response indicating success/failure
        """
        response = await self._send("lower_subdivision", {
            "subtool_index": subtool_index,
        })
        result = self._check_response(response, "Lower subdivision")
        return ZBrushResponse(
            success=True,
            message="Moved to lower subdivision level",
            data=result
        )
    
    async def higher_subdivision(self, subtool_index: Optional[int] = None) -> ZBrushResponse:
        """Go to higher subdivision level.
        
        Args:
            subtool_index: Subtool to modify (None=current)
            
        Returns:
            Response indicating success/failure
        """
        response = await self._send("higher_subdivision", {
            "subtool_index": subtool_index,
        })
        result = self._check_response(response, "Higher subdivision")
        return ZBrushResponse(
            success=True,
            message="Moved to higher subdivision level",
            data=result
        )
    
    async def delete_lower_subdivisions(self, subtool_index: Optional[int] = None) -> ZBrushResponse:
        """Delete all subdivision levels below current.
        
        Args:
            subtool_index: Subtool to modify (None=current)
            
        Returns:
            Response indicating success/failure
        """
        response = await self._send("delete_lower_subdivisions", {
            "subtool_index": subtool_index,
        })
        self._check_response(response, "Delete lower subdivisions")
        return ZBrushResponse(
            success=True,
            message="Lower subdivision levels deleted"
        )
    
    async def delete_higher_subdivisions(self, subtool_index: Optional[int] = None) -> ZBrushResponse:
        """Delete all subdivision levels above current.
        
        Args:
            subtool_index: Subtool to modify (None=current)
            
        Returns:
            Response indicating success/failure
        """
        response = await self._send("delete_higher_subdivisions", {
            "subtool_index": subtool_index,
        })
        self._check_response(response, "Delete higher subdivisions")
        return ZBrushResponse(
            success=True,
            message="Higher subdivision levels deleted"
        )
    
    async def mirror(self, axis: str = "x", merge: bool = True, subtool_index: Optional[int] = None) -> ZBrushResponse:
        """Mirror the mesh.
        
        Args:
            axis: Mirror axis (x, y, z)
            merge: Whether to merge the mirrored half
            subtool_index: Subtool to modify (None=current)
            
        Returns:
            Response indicating success/failure
        """
        response = await self._send("mirror", {
            "axis": axis,
            "merge": merge,
            "subtool_index": subtool_index,
        })
        self._check_response(response, "Mirror")
        return ZBrushResponse(
            success=True,
            message=f"Mirrored on {axis.upper()} axis"
        )
    
    async def close_holes(self, subtool_index: Optional[int] = None) -> ZBrushResponse:
        """Close holes in the mesh.
        
        Args:
            subtool_index: Subtool to modify (None=current)
            
        Returns:
            Response indicating success/failure
        """
        response = await self._send("close_holes", {
            "subtool_index": subtool_index,
        })
        self._check_response(response, "Close holes")
        return ZBrushResponse(
            success=True,
            message="Holes closed"
        )
    
    async def make_polymesh3d(self, subtool_index: Optional[int] = None) -> ZBrushResponse:
        """Convert to PolyMesh3D.
        
        Args:
            subtool_index: Subtool to convert (None=current)
            
        Returns:
            Response indicating success/failure
        """
        response = await self._send("make_polymesh3d", {
            "subtool_index": subtool_index,
        })
        self._check_response(response, "Make PolyMesh3D")
        return ZBrushResponse(
            success=True,
            message="Converted to PolyMesh3D"
        )
