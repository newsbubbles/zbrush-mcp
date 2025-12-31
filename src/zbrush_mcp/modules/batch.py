"""Batch operations module."""

from typing import Any, Dict, List, Optional

from ..models import (
    BatchApplyMaterialRequest,
    BatchDecimateRequest,
    BatchExportRequest,
    BatchOperationResult,
    BatchSubdivideRequest,
    ExportFormat,
    ZBrushResponse,
)
from .base import BaseModule


class BatchModule(BaseModule):
    """Handles batch operations across multiple subtools."""
    
    async def batch_decimate(self, request: BatchDecimateRequest) -> BatchOperationResult:
        """Decimate multiple subtools.
        
        Args:
            request: Batch decimation parameters
            
        Returns:
            Batch operation result
        """
        response = await self._send("batch_decimate", {
            "subtool_indices": request.subtool_indices,
            "target_percentage": request.target_percentage,
            "skip_hidden": request.skip_hidden,
        })
        result = self._check_response(response, "Batch decimate")
        return BatchOperationResult(
            total=result.get("total", 0),
            succeeded=result.get("succeeded", 0),
            failed=result.get("failed", 0),
            results=result.get("results", []),
        )
    
    async def batch_export(self, request: BatchExportRequest) -> BatchOperationResult:
        """Export multiple subtools.
        
        Args:
            request: Batch export parameters
            
        Returns:
            Batch operation result
        """
        response = await self._send("batch_export", {
            "output_dir": request.output_dir,
            "format": request.format.value,
            "subtool_indices": request.subtool_indices,
            "skip_hidden": request.skip_hidden,
            "name_prefix": request.name_prefix,
        })
        result = self._check_response(response, "Batch export")
        return BatchOperationResult(
            total=result.get("total", 0),
            succeeded=result.get("succeeded", 0),
            failed=result.get("failed", 0),
            results=result.get("results", []),
        )
    
    async def batch_subdivide(self, request: BatchSubdivideRequest) -> BatchOperationResult:
        """Subdivide multiple subtools.
        
        Args:
            request: Batch subdivision parameters
            
        Returns:
            Batch operation result
        """
        response = await self._send("batch_subdivide", {
            "subtool_indices": request.subtool_indices,
            "levels": request.levels,
            "skip_hidden": request.skip_hidden,
        })
        result = self._check_response(response, "Batch subdivide")
        return BatchOperationResult(
            total=result.get("total", 0),
            succeeded=result.get("succeeded", 0),
            failed=result.get("failed", 0),
            results=result.get("results", []),
        )
    
    async def batch_apply_material(self, request: BatchApplyMaterialRequest) -> BatchOperationResult:
        """Apply material to multiple subtools.
        
        Args:
            request: Batch material application parameters
            
        Returns:
            Batch operation result
        """
        response = await self._send("batch_apply_material", {
            "material_name": request.material_name,
            "subtool_indices": request.subtool_indices,
            "skip_hidden": request.skip_hidden,
        })
        result = self._check_response(response, "Batch apply material")
        return BatchOperationResult(
            total=result.get("total", 0),
            succeeded=result.get("succeeded", 0),
            failed=result.get("failed", 0),
            results=result.get("results", []),
        )
    
    async def batch_rename(
        self,
        prefix: str = "",
        suffix: str = "",
        start_number: int = 1,
        subtool_indices: Optional[List[int]] = None,
    ) -> BatchOperationResult:
        """Rename multiple subtools with pattern.
        
        Args:
            prefix: Name prefix
            suffix: Name suffix
            start_number: Starting number for numbering
            subtool_indices: Indices to rename (None=all)
            
        Returns:
            Batch operation result
        """
        response = await self._send("batch_rename", {
            "prefix": prefix,
            "suffix": suffix,
            "start_number": start_number,
            "subtool_indices": subtool_indices,
        })
        result = self._check_response(response, "Batch rename")
        return BatchOperationResult(
            total=result.get("total", 0),
            succeeded=result.get("succeeded", 0),
            failed=result.get("failed", 0),
            results=result.get("results", []),
        )
    
    async def batch_visibility(
        self,
        visible: bool,
        subtool_indices: Optional[List[int]] = None,
    ) -> BatchOperationResult:
        """Set visibility for multiple subtools.
        
        Args:
            visible: Whether to show or hide
            subtool_indices: Indices to modify (None=all)
            
        Returns:
            Batch operation result
        """
        response = await self._send("batch_visibility", {
            "visible": visible,
            "subtool_indices": subtool_indices,
        })
        result = self._check_response(response, "Batch visibility")
        return BatchOperationResult(
            total=result.get("total", 0),
            succeeded=result.get("succeeded", 0),
            failed=result.get("failed", 0),
            results=result.get("results", []),
        )
    
    async def batch_dynamesh(
        self,
        resolution: int = 128,
        subtool_indices: Optional[List[int]] = None,
        skip_hidden: bool = True,
    ) -> BatchOperationResult:
        """Apply Dynamesh to multiple subtools.
        
        Args:
            resolution: Dynamesh resolution
            subtool_indices: Indices to process (None=all)
            skip_hidden: Skip hidden subtools
            
        Returns:
            Batch operation result
        """
        response = await self._send("batch_dynamesh", {
            "resolution": resolution,
            "subtool_indices": subtool_indices,
            "skip_hidden": skip_hidden,
        })
        result = self._check_response(response, "Batch dynamesh")
        return BatchOperationResult(
            total=result.get("total", 0),
            succeeded=result.get("succeeded", 0),
            failed=result.get("failed", 0),
            results=result.get("results", []),
        )
    
    async def batch_zremesher(
        self,
        target_poly_count: int = 5000,
        subtool_indices: Optional[List[int]] = None,
        skip_hidden: bool = True,
    ) -> BatchOperationResult:
        """Apply ZRemesher to multiple subtools.
        
        Args:
            target_poly_count: Target polygon count (in thousands)
            subtool_indices: Indices to process (None=all)
            skip_hidden: Skip hidden subtools
            
        Returns:
            Batch operation result
        """
        response = await self._send("batch_zremesher", {
            "target_poly_count": target_poly_count,
            "subtool_indices": subtool_indices,
            "skip_hidden": skip_hidden,
        })
        result = self._check_response(response, "Batch zremesher")
        return BatchOperationResult(
            total=result.get("total", 0),
            succeeded=result.get("succeeded", 0),
            failed=result.get("failed", 0),
            results=result.get("results", []),
        )
    
    async def batch_mirror(
        self,
        axis: str = "x",
        merge: bool = True,
        subtool_indices: Optional[List[int]] = None,
        skip_hidden: bool = True,
    ) -> BatchOperationResult:
        """Mirror multiple subtools.
        
        Args:
            axis: Mirror axis (x, y, z)
            merge: Whether to merge mirrored half
            subtool_indices: Indices to process (None=all)
            skip_hidden: Skip hidden subtools
            
        Returns:
            Batch operation result
        """
        response = await self._send("batch_mirror", {
            "axis": axis,
            "merge": merge,
            "subtool_indices": subtool_indices,
            "skip_hidden": skip_hidden,
        })
        result = self._check_response(response, "Batch mirror")
        return BatchOperationResult(
            total=result.get("total", 0),
            succeeded=result.get("succeeded", 0),
            failed=result.get("failed", 0),
            results=result.get("results", []),
        )
    
    async def process_files(
        self,
        input_files: List[str],
        output_dir: str,
        operations: List[Dict[str, Any]],
        export_format: ExportFormat = ExportFormat.OBJ,
    ) -> BatchOperationResult:
        """Process multiple ZBrush files with operations.
        
        Args:
            input_files: List of input file paths
            output_dir: Output directory for processed files
            operations: List of operations to apply to each file
            export_format: Format for exported files
            
        Returns:
            Batch operation result
        """
        response = await self._send("process_files", {
            "input_files": input_files,
            "output_dir": output_dir,
            "operations": operations,
            "export_format": export_format.value,
        })
        result = self._check_response(response, "Process files")
        return BatchOperationResult(
            total=result.get("total", 0),
            succeeded=result.get("succeeded", 0),
            failed=result.get("failed", 0),
            results=result.get("results", []),
        )
