"""Base module class for ZBrush operations."""

from typing import TYPE_CHECKING, Any, Dict, Optional

if TYPE_CHECKING:
    from .bridge import ZBrushBridge


class BaseModule:
    """Base class for ZBrush operation modules.
    
    Each module encapsulates a category of ZBrush operations
    and communicates through the bridge.
    """
    
    def __init__(self, bridge: "ZBrushBridge"):
        """Initialize module with bridge reference.
        
        Args:
            bridge: The communication bridge to ZBrush
        """
        self._bridge = bridge
    
    async def _send(self, command: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Send command through bridge.
        
        Args:
            command: Command type to send
            params: Optional parameters for the command
            
        Returns:
            Response dictionary from ZBrush
        """
        return await self._bridge.send_command(command, params)
    
    def _check_response(self, response: Dict[str, Any], operation: str) -> Any:
        """Check response for errors and extract result.
        
        Args:
            response: Response from ZBrush
            operation: Name of operation for error messages
            
        Returns:
            The result data from the response
            
        Raises:
            RuntimeError: If the response indicates an error
        """
        if response.get("status") == "error":
            raise RuntimeError(f"{operation} failed: {response.get('message', 'Unknown error')}")
        return response.get("result", {})
