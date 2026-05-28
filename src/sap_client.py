import os
import logging
import httpx
from typing import Any
from .config import SAPConfig

logger = logging.getLogger("sap-s4hana-mcp.client")

class SAPClient:
    PO_SERVICE = "/sap/opu/odata/sap/API_PURCHASEORDER_PROCESS_SRV"

    def __init__(self):
        self.config = SAPConfig.from_env()
        self._client = httpx.AsyncClient(
            base_url=self.config.base_url,
            timeout=httpx.Timeout(30.0),
            verify=self.config.ssl_verify,
        )

    def _get_auth_headers(self) -> dict:
        if self.config.auth_type == "oauth2":
            return {"Authorization": f"Bearer {self.config.oauth_token}"}
        elif self.config.auth_type == "apikey":
            return {"APIKey": self.config.password}
        return {}

    def _get_basic_auth(self):
        if self.config.auth_type == "basic" and self.config.username:
            return (self.config.username, self.config.password)
        return None

    async def get(self, endpoint: str, params: dict = None) -> dict:
        url = f"{self.PO_SERVICE}{endpoint}"
        merged_params = {"$format": "json", **(params or {})}
        response = await self._client.get(
            url,
            params=merged_params,
            headers=self._get_auth_headers(),
            auth=self._get_basic_auth(),
        )
        response.raise_for_status()
        return response.json()

    async def close(self):
        await self._client.aclose()