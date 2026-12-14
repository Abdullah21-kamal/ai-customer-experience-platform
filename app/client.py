"""HTTP client for the local FastAPI backend. The web UI never touches the database or the pipeline directly:
every read and every action goes through the API, so the API's role and tenant checks apply to the UI too."""
from __future__ import annotations

import os
import pathlib

import httpx

ROOT = pathlib.Path(__file__).resolve().parents[1]
API_URL = os.getenv("CXP_API_URL", "http://127.0.0.1:8000")


class ApiError(Exception):
    def __init__(self, status: int | None, detail: str):
        super().__init__(detail)
        self.status, self.detail = status, detail


def _token() -> str:
    tok = os.getenv("CXP_API_TOKEN", "")
    if tok:
        return tok
    env = ROOT / ".env"
    if env.exists():
        for line in env.read_text(encoding="utf-8").splitlines():
            if line.strip().startswith("CXP_API_TOKEN="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    return ""


class Api:
    def __init__(self, role: str, customer_id: str | None = None, base_url: str = API_URL,
                 transport: httpx.BaseTransport | None = None):
        headers = {"X-CXP-Token": _token(), "X-CXP-Role": role}
        if customer_id:
            headers["X-CXP-Customer"] = customer_id
        self.http = httpx.Client(base_url=base_url, headers=headers, timeout=httpx.Timeout(10, read=900),
                                 transport=transport)

    def _do(self, method: str, path: str, **kw):
        try:
            r = self.http.request(method, path, **kw)
        except httpx.HTTPError as e:
            raise ApiError(None, f"The backend API at {API_URL} is not reachable ({type(e).__name__}). "
                                 "Start it with scripts/start_app.ps1.") from e
        if r.status_code >= 400:
            try:
                detail = r.json().get("detail")
            except Exception:  # noqa: BLE001
                detail = r.text[:300]
            raise ApiError(r.status_code, str(detail))
        return r.text if "text/plain" in r.headers.get("content-type", "") else r.json()

    def get(self, path: str, **params):
        return self._do("GET", path, params={k: v for k, v in params.items() if v not in (None, "")})

    def post(self, path: str, body: dict):
        return self._do("POST", path, json=body)


def health(base_url: str = API_URL) -> dict | None:
    try:
        return httpx.get(base_url + "/api/health", timeout=5).json()
    except Exception:  # noqa: BLE001
        return None


def service_up(url: str, timeout: float = 0.6) -> bool:
    try:
        return httpx.get(url, timeout=timeout).status_code < 500
    except Exception:  # noqa: BLE001
        return False
