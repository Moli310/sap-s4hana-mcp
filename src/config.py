import os
from dataclasses import dataclass

@dataclass
class SAPConfig:
    base_url: str
    auth_type: str
    username: str
    password: str
    oauth_token: str
    ssl_verify: bool

    @classmethod
    def from_env(cls) -> "SAPConfig":
        base_url = os.environ.get("SAP_BASE_URL")
        if not base_url:
            raise EnvironmentError(
                "SAP_BASE_URL is required. "
                "Set it to your S/4HANA host, e.g. https://my-s4hana.corp.com"
            )
        auth_type = os.environ.get("SAP_AUTH_TYPE", "basic").lower()
        ssl_verify = os.environ.get("SAP_SSL_VERIFY", "true").lower() != "false"

        return cls(
            base_url=base_url.rstrip("/"),
            auth_type=auth_type,
            username=os.environ.get("SAP_USERNAME", ""),
            password=os.environ.get("SAP_PASSWORD", ""),
            oauth_token=os.environ.get("SAP_OAUTH_TOKEN", ""),
            ssl_verify=ssl_verify,
        )