#  SAP S/4HANA MCP Server

A production-ready **Model Context Protocol (MCP) server** built in Python that connects **Anthropic Claude AI** to **SAP S/4HANA Purchase Order data** via standard OData REST APIs — enabling natural language querying of SAP directly inside Claude Desktop.

---

## 💡 What It Does

Instead of logging into SAP and running transactions manually, you can ask Claude:

> *"Show me the last 5 purchase orders"*
> *"Get all open POs for vendor IBM"*
> *"What are the line items for PO 4500000123?"*
> *"Show me all blocked purchase orders"*

Claude calls your MCP server, which queries SAP S/4HANA in real time and returns the results.

---

## 🛠️ Tools Available

| Tool | Description |
|------|-------------|
| `get_purchase_orders` | List POs with optional date filters |
| `get_purchase_order_by_id` | Get a single PO by number |
| `get_purchase_order_items` | Get all line items for a PO |
| `get_purchase_orders_by_vendor` | Get all POs for a specific vendor |
| `get_purchase_orders_by_status` | Filter POs by open / closed / blocked |

---

## ⚡ Quick Start

### 1. Clone the repo
```bash
git clone https://github.com/Moli310/sap-s4hana-mcp.git
cd sap-s4hana-mcp
```

### 2. Create virtual environment
```bash
python -m venv venv
venv\Scripts\activate       # Windows
source venv/bin/activate    # Mac/Linux
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure environment variables
```bash
cp .env.example .env
# Edit .env with your SAP credentials
```

### 5. Run tests
```bash
python -m pytest tests/ -v
```

---

## 🔐 Authentication

Supports 3 authentication methods:

| Method | Use Case |
|--------|---------|
| **API Key** | SAP API Business Hub sandbox |
| **Basic Auth** | SAP on-premises / SAP RISE |
| **OAuth2** | SAP BTP Cloud |

Configure in your `.env` file:

```env
# SAP Sandbox (API Key)
SAP_BASE_URL=https://sandbox.api.sap.com/s4hanacloud
SAP_AUTH_TYPE=apikey
SAP_PASSWORD=YOUR_API_KEY

# On-Premises (Basic Auth)
SAP_BASE_URL=https://your-s4hana.company.com
SAP_AUTH_TYPE=basic
SAP_USERNAME=your_username
SAP_PASSWORD=your_password
```

---

## 🔌 Claude Desktop Integration

Add to your `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "sap-s4hana-purchase-orders": {
      "command": "python",
      "args": ["-m", "src.server"],
      "cwd": "/path/to/sap-s4hana-mcp",
      "env": {
        "SAP_BASE_URL": "https://sandbox.api.sap.com/s4hanacloud",
        "SAP_AUTH_TYPE": "apikey",
        "SAP_PASSWORD": "YOUR_API_KEY",
        "PYTHONPATH": "/path/to/sap-s4hana-mcp"
      }
    }
  }
}
```

---

## 📁 Project Structure

```
sap-s4hana-mcp/
├── src/
│   ├── __init__.py      # Package init
│   ├── server.py        # MCP server entry point
│   ├── sap_client.py    # SAP OData HTTP client
│   ├── config.py        # Environment config loader
│   └── tools.py         # All 5 PO tool handlers
├── tests/
│   └── test_tools.py    # 8 unit tests (mocked)
├── .env.example         # Environment template
├── requirements.txt     # Dependencies
└── README.md
```

---

## 🧪 Tests

```bash
python -m pytest tests/ -v
```

All 8 tests pass without a live SAP connection — uses mocked OData responses.

```
PASSED tests/test_tools.py::test_get_purchase_orders_returns_results
PASSED tests/test_tools.py::test_get_purchase_orders_empty
PASSED tests/test_tools.py::test_get_purchase_order_by_id
PASSED tests/test_tools.py::test_get_purchase_order_by_id_not_found
PASSED tests/test_tools.py::test_get_purchase_order_items
PASSED tests/test_tools.py::test_get_purchase_orders_by_vendor
PASSED tests/test_tools.py::test_get_purchase_orders_by_status_open
PASSED tests/test_tools.py::test_get_purchase_orders_by_status_invalid
```

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| AI Protocol | Model Context Protocol (MCP) |
| AI Model | Anthropic Claude |
| SAP API | OData V2 (API_PURCHASEORDER_PROCESS_SRV) |
| Language | Python 3.11+ |
| HTTP Client | httpx (async) |
| Auth | API Key / Basic Auth / OAuth2 |
| Testing | pytest + pytest-asyncio |

---

