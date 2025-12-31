"""Timeline and animation operations module."""

from typing import List, Optional

from ..models import (
    CreateKeyframeRequest,
    DeleteKeyframeRequest,
    ImageFormat,
    RenderTurntableRequest,
    SetTimelineFrameRequest,
    TimelineInfo,
    ZBrushResponse,
)
from .base import BaseModule


class TimelineModule(BaseModule):
    """Handles timeline and animation operations."""
    
    async def get_timeline_info(self) -> TimelineInfo:
        """Get information about the timeline.
        
        Returns:
            Timeline information
        """
        response = await self._send("get_timeline_info")
        result = self._check_response(response, "Get timeline info")
        return TimelineInfo(
            current_frame=result.get("current_frame", 0),
            total_frames=result.get("total_frames", 0),
            keyframe_count=result.get("keyframe_count", 0),
            fps=result.get("fps", 30),
        )
    
    async def set_frame(self, request: SetTimelineFrameRequest) -> ZBrushResponse:
        """Set the current timeline frame.
        
        Args:
            request: Frame parameters
            
        Returns:
            Response indicating success/failure
        """
        response = await self._send("set_timeline_frame", {
            "frame": request.frame,
        })
        self._check_response(response, "Set timeline frame")
        return ZBrushResponse(
            success=True,
            message=f"Moved to frame {request.frame}"
        )
    
    async def create_keyframe(self, request: CreateKeyframeRequest) -> ZBrushResponse:
        """Create a keyframe.
        
        Args:
            request: Keyframe parameters
            
        Returns:
            Response indicating success/failure
        """
        response = await self._send("create_keyframe", {
            "frame": request.frame,
            "subtool_index": request.subtool_index,
        })
        result = self._check_response(response, "Create keyframe")
        return ZBrushResponse(
            success=True,
            message="Keyframe created",
            data=result
        )
    
    async def delete_keyframe(self, request: DeleteKeyframeRequest) -> ZBrushResponse:
        """Delete a keyframe.
        
        Args:
            request: Keyframe deletion parameters
            
        Returns:
            Response indicating success/failure
        """
        response = await self._send("delete_keyframe", {
            "frame": request.frame,
            "subtool_index": request.subtool_index,
        })
        self._check_response(response, "Delete keyframe")
        return ZBrushResponse(
            success=True,
            message=f"Keyframe at frame {request.frame} deleted"
        )
    
    async def render_turntable(self, request: RenderTurntableRequest) -> ZBrushResponse:
        """Render a turntable animation.
        
        Args:
            request: Turntable render parameters
            
        Returns:
            Response with render info
        """
        response = await self._send("render_turntable", {
            "output_dir": request.output_dir,
            "frames": request.frames,
            "format": request.format.value,
            "render_bpr": request.render_bpr,
        })
        result = self._check_response(response, "Render turntable")
        return ZBrushResponse(
            success=True,
            message=f"Turntable rendered: {request.frames} frames",
            data=result
        )
    
    async def play_timeline(self) -> ZBrushResponse:
        """Play the timeline animation.
        
        Returns:
            Response indicating success/failure
        """
        response = await self._send("play_timeline")
        self._check_response(response, "Play timeline")
        return ZBrushResponse(
            success=True,
            message="Timeline playing"
        )
    
    async def stop_timeline(self) -> ZBrushResponse:
        """Stop the timeline animation.
        
        Returns:
            Response indicating success/failure
        """
        response = await self._send("stop_timeline")
        self._check_response(response, "Stop timeline")
        return ZBrushResponse(
            success=True,
            message="Timeline stopped"
        )
    
    async def goto_first_frame(self) -> ZBrushResponse:
        """Go to the first frame.
        
        Returns:
            Response indicating success/failure
        """
        response = await self._send("goto_first_frame")
        self._check_response(response, "Goto first frame")
        return ZBrushResponse(
            success=True,
            message="Moved to first frame"
        )
    
    async def goto_last_frame(self) -> ZBrushResponse:
        """Go to the last frame.
        
        Returns:
            Response indicating success/failure
        """
        response = await self._send("goto_last_frame")
        self._check_response(response, "Goto last frame")
        return ZBrushResponse(
            success=True,
            message="Moved to last frame"
        )
    
    async def next_frame(self) -> ZBrushResponse:
        """Advance to the next frame.
        
        Returns:
            Response indicating success/failure
        """
        response = await self._send("next_frame")
        self._check_response(response, "Next frame")
        return ZBrushResponse(
            success=True,
            message="Advanced to next frame"
        )
    
    async def previous_frame(self) -> ZBrushResponse:
        """Go to the previous frame.
        
        Returns:
            Response indicating success/failure
        """
        response = await self._send("previous_frame")
        self._check_response(response, "Previous frame")
        return ZBrushResponse(
            success=True,
            message="Moved to previous frame"
        )
    
    async def set_timeline_range(self, start: int, end: int) -> ZBrushResponse:
        """Set the timeline range.
        
        Args:
            start: Start frame
            end: End frame
            
        Returns:
            Response indicating success/failure
        """
        response = await self._send("set_timeline_range", {
            "start": start,
            "end": end,
        })
        self._check_response(response, "Set timeline range")
        return ZBrushResponse(
            success=True,
            message=f"Timeline range set: {start} to {end}"
        )
    
    async def list_keyframes(self, subtool_index: Optional[int] = None) -> List[int]:
        """List all keyframe positions.
        
        Args:
            subtool_index: Subtool to query (None=current)
            
        Returns:
            List of frame numbers with keyframes
        """
        response = await self._send("list_keyframes", {
            "subtool_index": subtool_index,
        })
        result = self._check_response(response, "List keyframes")
        return result.get("keyframes", [])
