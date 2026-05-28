import pytest
from unittest.mock import AsyncMock, MagicMock
from src.tools import (
    get_purchase_orders,
    get_purchase_order_by_id,
    get_purchase_order_items,
    get_purchase_orders_by_vendor,
    get_purchase_orders_by_status,
)

MOCK_PO = {
    "PurchaseOrder": "4500000123",
    "Supplier": "0000100456",
    "SupplierName": "ACME Supplies GmbH",
    "CompanyCode": "1000",
    "PurchasingOrganization": "1000",
    "PurchaseOrderDate": "2025-01-15",
    "DocumentCurrency": "EUR",
    "NetPaymentAmount": "12500.00",
    "ProcessingStatus": "01",
    "CreatedByUser": "J.SMITH",
}

MOCK_PO_ITEM = {
    "PurchaseOrder": "4500000123",
    "PurchaseOrderItem": "00010",
    "Material": "MAT-100200",
    "PurchaseOrderItemText": "Steel Brackets 50mm",
    "OrderQuantity": "500",
    "PurchaseOrderQuantityUnit": "EA",
    "NetPriceAmount": "25.00",
    "DocumentCurrency": "EUR",
}

def make_mock_client(response_data: dict) -> MagicMock:
    client = MagicMock()
    client.get = AsyncMock(return_value=response_data)
    return client

async def test_get_purchase_orders_returns_results():
    client = make_mock_client({"d": {"results": [MOCK_PO]}})
    result = await get_purchase_orders(client, {"top": 5})
    assert "4500000123" in result
    assert "ACME Supplies GmbH" in result

async def test_get_purchase_orders_empty():
    client = make_mock_client({"d": {"results": []}})
    result = await get_purchase_orders(client, {})
    assert "No Purchase Orders found" in result

async def test_get_purchase_order_by_id():
    client = make_mock_client({"d": MOCK_PO})
    result = await get_purchase_order_by_id(client, {"purchase_order": "4500000123"})
    assert "4500000123" in result
    assert "ACME Supplies GmbH" in result

async def test_get_purchase_order_by_id_not_found():
    client = make_mock_client({"d": {}})
    result = await get_purchase_order_by_id(client, {"purchase_order": "9999999999"})
    assert "not found" in result

async def test_get_purchase_order_items():
    client = make_mock_client({"d": {"results": [MOCK_PO_ITEM]}})
    result = await get_purchase_order_items(client, {"purchase_order": "4500000123"})
    assert "MAT-100200" in result
    assert "500" in result

async def test_get_purchase_orders_by_vendor():
    client = make_mock_client({"d": {"results": [MOCK_PO]}})
    result = await get_purchase_orders_by_vendor(client, {"vendor": "0000100456"})
    assert "4500000123" in result

async def test_get_purchase_orders_by_status_open():
    client = make_mock_client({"d": {"results": [MOCK_PO]}})
    result = await get_purchase_orders_by_status(client, {"status": "open"})
    assert "4500000123" in result

async def test_get_purchase_orders_by_status_invalid():
    client = make_mock_client({"d": {"results": []}})
    result = await get_purchase_orders_by_status(client, {"status": "invalid"})
    assert "Invalid status" in result