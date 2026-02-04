"""
Sistema de Tools do Chat.
"""
from domain.chat.tools.base import ChatTool, ToolResult
from domain.chat.tools.registry import ToolRegistry
from domain.chat.tools.implementations import (
    ListProductsTool,
    FindCustomerTool,
    CreateOrderTool,
    QueryOrderTool,
)

__all__ = [
    "ChatTool",
    "ToolResult",
    "ToolRegistry",
    "ListProductsTool",
    "FindCustomerTool",
    "CreateOrderTool",
    "QueryOrderTool",
]
