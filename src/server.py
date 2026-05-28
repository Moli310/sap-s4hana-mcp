from dotenv import load_dotenv
load_dotenv()

import asyncio
import logging
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

from .sap_client import SAPClient
from .tools import (
    get_purchase_orders,
    get_purchase_order_by_id,
    get_purchase_order_items,
    get_purchase_orders_by_vendor,
    get_purchase_orders_by_status,
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("sap-s4hana-mcp")

app = Server("sap-s4hana-mcp")

@app.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(
            name="get_purchase_orders",
            description="Retrieve a list of Purchase Orders from SAP S/4HANA.",
            inputSchema={
                "type": "object",
                "properties": {
                    "top": {"type": "integer", "description": "Max records to return", "default": 20},
                    "date_from": {"type": "string", "description": "Filter from date (YYYY-MM-DD)"},
                    "date_to": {"type": "string", "description": "Filter to date (YYYY-MM-DD)"},
                },
            },
        ),
        Tool(
            name="get_purchase_order_by_id",
            description="Retrieve a single Purchase Order by PO number.",
            inputSchema={
                "type": "object",
                "properties": {
                    "purchase_order": {"type": "string", "description": "PO number e.g. '4500000123'"}
                },
                "required": ["purchase_order"],
            },
        ),
        Tool(
            name="get_purchase_order_items",
            description="Retrieve all line items for a specific Purchase Order.",
            inputSchema={
                "type": "object",
                "properties": {
                    "purchase_order": {"type": "string", "description": "PO number"}
                },
                "required": ["purchase_order"],
            },
        ),
        Tool(
            name="get_purchase_orders_by_vendor",
            description="Retrieve all Purchase Orders for a specific vendor.",
            inputSchema={
                "type": "object",
                "properties": {
                    "vendor": {"type": "string", "description": "Vendor account number"},
                    "top": {"type": "integer", "description": "Max records to return", "default": 20},
                },
                "required": ["vendor"],
            },
        ),
        Tool(
            name="get_purchase_orders_by_status",
            description="Retrieve Purchase Orders filtered by status.",
            inputSchema={
                "type": "object",
                "properties": {
                    "status": {"type": "string", "enum": ["open", "closed", "blocked"]},
                    "top": {"type": "integer", "default": 20},
                },
                "required": ["status"],
            },
        ),
    ]

@app.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    logger.info(f"Tool called: {name} | Args: {arguments}")
    client = SAPClient()
    try:
        if name == "get_purchase_orders":
            result = await get_purchase_orders(client, arguments)
        elif name == "get_purchase_order_by_id":
            result = await get_purchase_order_by_id(client, arguments)
        elif name == "get_purchase_order_items":
            result = await get_purchase_order_items(client, arguments)
        elif name == "get_purchase_orders_by_vendor":
            result = await get_purchase_orders_by_vendor(client, arguments)
        elif name == "get_purchase_orders_by_status":
            result = await get_purchase_orders_by_status(client, arguments)
        else:
            result = f"Unknown tool: {name}"
    except Exception as e:
        logger.error(f"Tool error [{name}]: {e}")
        result = f"Error executing {name}: {str(e)}"
    return [TextContent(type="text", text=result)]

async def main():
    async with stdio_server() as (read_stream, write_stream):
        await app.run(read_stream, write_stream, app.create_initialization_options())

if __name__ == "__main__":
    asyncio.run(main())