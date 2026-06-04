import json
import ssl
import urllib.error
import urllib.request
from base64 import b64encode
from typing import Any, Dict, Optional

from app.search.interface.search_sink_interface import SearchSinkInterface


class HttpSearchSinkBase(SearchSinkInterface):
    def __init__(
        self,
        index_name: str,
        base_url: str,
        username: str = "",
        password: str = "",
        verify_tls: bool = False,
    ):
        self.index_name = index_name
        self.base_url = base_url.rstrip("/")
        self.username = username
        self.password = password
        self.verify_tls = verify_tls

    def ensure_index(self) -> None:
        self._request("PUT", f"/{self.index_name}", payload={})

    def upsert(self, document_id: str, document: Dict[str, Any]) -> None:
        self._request("PUT", f"/{self.index_name}/_doc/{document_id}", payload=document)

    def delete(self, document_id: str) -> None:
        self._request("DELETE", f"/{self.index_name}/_doc/{document_id}")

    def _request(self, method: str, path: str, payload: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        url = f"{self.base_url}{path}"
        body = None if payload is None else json.dumps(payload).encode("utf-8")
        request = urllib.request.Request(url=url, data=body, method=method)
        request.add_header("Content-Type", "application/json")

        if self.username:
            auth_bytes = f"{self.username}:{self.password}".encode("utf-8")
            request.add_header("Authorization", f"Basic {b64encode(auth_bytes).decode('ascii')}")

        context = None
        if not self.verify_tls and url.startswith("https://"):
            context = ssl._create_unverified_context()

        try:
            with urllib.request.urlopen(request, context=context) as response:
                raw = response.read().decode("utf-8").strip()
                return json.loads(raw) if raw else {}
        except urllib.error.HTTPError as exc:
            if method == "PUT" and path == f"/{self.index_name}" and exc.code == 400:
                body = exc.read().decode("utf-8")
                if "resource_already_exists_exception" in body:
                    return {}

            if method == "DELETE" and exc.code == 404:
                return {}

            raise RuntimeError(f"search request failed: {method} {url} -> {exc.code}") from exc
