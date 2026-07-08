"""Kakao Local API adapter."""

from dataclasses import dataclass

import requests

from roadview_core.constants import KAKAO_LOCAL_BASE
from roadview_core.json_types import JsonObject, JsonValue


@dataclass(frozen=True, slots=True)
class KakaoClientError(RuntimeError):
    """Raised when Kakao reverse geocoding fails."""

    message: str
    status_code: int | None = None

    def __str__(self) -> str:
        if self.status_code is None:
            return self.message
        return f"{self.message} (status={self.status_code})"


class KakaoRestClient:
    """Small synchronous Kakao reverse-geocoding client."""

    def __init__(self, rest_key: str, session: requests.Session | None = None, timeout_s: float = 10.0) -> None:
        key = rest_key.strip()
        if not key:
            raise KakaoClientError("Kakao REST API key is required.")
        self._session = session or requests.Session()
        self._headers = {"Authorization": f"KakaoAK {key}"}
        self._timeout_s = timeout_s

    def reverse_geocode(self, lon: float, lat: float) -> str:
        """Return a road or parcel address for WGS84 lon/lat coordinates."""
        try:
            response = self._session.get(
                f"{KAKAO_LOCAL_BASE}/v2/local/geo/coord2address.json",
                params={"x": lon, "y": lat},
                headers=self._headers,
                timeout=self._timeout_s,
            )
        except requests.RequestException as exc:
            raise KakaoClientError(f"Kakao address request failed: {exc}") from exc
        if response.status_code != 200:
            raise KakaoClientError(response.text, status_code=response.status_code)
        try:
            data = response.json()
        except requests.JSONDecodeError as exc:
            raise KakaoClientError("Kakao response was not valid JSON.") from exc
        return _address_from_response(data if isinstance(data, dict) else {})


def _address_from_response(data: JsonObject) -> str:
    docs = data.get("documents")
    if not isinstance(docs, list) or not docs:
        return ""
    top = docs[0]
    if not isinstance(top, dict):
        return ""
    road_name = _address_name(top.get("road_address"))
    return road_name or _address_name(top.get("address"))


def _address_name(value: JsonValue) -> str:
    if not isinstance(value, dict):
        return ""
    name = value.get("address_name")
    return name if isinstance(name, str) else ""
