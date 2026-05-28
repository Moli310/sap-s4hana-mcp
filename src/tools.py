from .sap_client import SAPClient

PO_STATUS_MAP = {
    "01": "Open", "02": "Partially Delivered",
    "03": "Fully Delivered", "04": "Closed", "05": "Blocked",
}
STATUS_FILTER_MAP = {"open": "01", "closed": "04", "blocked": "05"}

def _format_po_header(po: dict) -> str:
    status_code = po.get("ProcessingStatus", "")
    status_label = PO_STATUS_MAP.get(status_code, status_code or "Unknown")
    return (
        f"PO Number    : {po.get('PurchaseOrder', 'N/A')}\n"
        f"Vendor       : {po.get('Supplier', 'N/A')} — {po.get('SupplierName', '')}\n"
        f"Company Code : {po.get('CompanyCode', 'N/A')}\n"
        f"Doc. Date    : {po.get('PurchaseOrderDate', 'N/A')}\n"
        f"Currency     : {po.get('DocumentCurrency', 'N/A')}\n"
        f"Net Value    : {po.get('NetPaymentAmount', 'N/A')}\n"
        f"Status       : {status_label}\n"
    )

def _format_po_item(item: dict) -> str:
    return (
        f"  Item {item.get('PurchaseOrderItem', '?'):>5} | "
        f"Material: {item.get('Material', 'N/A'):20} | "
        f"Qty: {item.get('OrderQuantity', '?')} {item.get('PurchaseOrderQuantityUnit', '')} | "
        f"Net Price: {item.get('NetPriceAmount', '?')} {item.get('DocumentCurrency', '')}\n"
    )

async def get_purchase_orders(client: SAPClient, args: dict) -> str:
    top = args.get("top", 20)
    params = {"$top": top, "$orderby": "PurchaseOrderDate desc"}
    if args.get("date_from"):
        params["$filter"] = f"PurchaseOrderDate ge datetime'{args['date_from']}T00:00:00'"
    data = await client.get("/A_PurchaseOrder", params)
    records = data.get("d", {}).get("results", [])
    if not records:
        return "No Purchase Orders found."
    lines = [f"Found {len(records)} Purchase Order(s):\n", "="*60 + "\n"]
    for po in records:
        lines.append(_format_po_header(po))
        lines.append("-"*60 + "\n")
    return "".join(lines)

async def get_purchase_order_by_id(client: SAPClient, args: dict) -> str:
    po_number = args["purchase_order"].strip()
    data = await client.get(f"/A_PurchaseOrder('{po_number}')")
    po = data.get("d", {})
    if not po:
        return f"Purchase Order '{po_number}' not found."
    return f"Purchase Order Details:\n{'='*60}\n{_format_po_header(po)}"

async def get_purchase_order_items(client: SAPClient, args: dict) -> str:
    po_number = args["purchase_order"].strip()
    data = await client.get("/A_PurchaseOrderItem",
        {"$filter": f"PurchaseOrder eq '{po_number}'", "$orderby": "PurchaseOrderItem asc"})
    items = data.get("d", {}).get("results", [])
    if not items:
        return f"No line items found for PO '{po_number}'."
    lines = [f"Line Items for PO {po_number} ({len(items)} items):\n", "="*60 + "\n"]
    for item in items:
        lines.append(_format_po_item(item))
    return "".join(lines)

async def get_purchase_orders_by_vendor(client: SAPClient, args: dict) -> str:
    vendor = args["vendor"].strip()
    top = args.get("top", 20)
    data = await client.get("/A_PurchaseOrder",
        {"$filter": f"Supplier eq '{vendor}'", "$top": top, "$orderby": "PurchaseOrderDate desc"})
    records = data.get("d", {}).get("results", [])
    if not records:
        return f"No POs found for vendor '{vendor}'."
    lines = [f"POs for Vendor {vendor} ({len(records)} found):\n", "="*60 + "\n"]
    for po in records:
        lines.append(_format_po_header(po))
        lines.append("-"*60 + "\n")
    return "".join(lines)

async def get_purchase_orders_by_status(client: SAPClient, args: dict) -> str:
    status_label = args["status"].lower()
    top = args.get("top", 20)
    status_code = STATUS_FILTER_MAP.get(status_label)
    if not status_code:
        return f"Invalid status '{status_label}'. Choose: open, closed, blocked."
    data = await client.get("/A_PurchaseOrder",
        {"$filter": f"ProcessingStatus eq '{status_code}'", "$top": top})
    records = data.get("d", {}).get("results", [])
    if not records:
        return f"No {status_label} Purchase Orders found."
    lines = [f"{status_label.capitalize()} POs ({len(records)} found):\n", "="*60 + "\n"]
    for po in records:
        lines.append(_format_po_header(po))
        lines.append("-"*60 + "\n")
    return "".join(lines)