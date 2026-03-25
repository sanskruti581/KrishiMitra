from __future__ import annotations

from urllib.parse import quote_plus

from app.core.config import get_settings
from app.schemas.maps import MapContextResponse


class MapsService:
    def __init__(self) -> None:
        self.settings = get_settings()

    def build_market_map_context(self, *, district: str) -> MapContextResponse:
        query = quote_plus(f"mandi market {district} Maharashtra")
        search_url = f"https://www.google.com/maps/search/?api=1&query={query}"
        static_url: str | None = None

        if self.settings.google_maps_api_key and "your_" not in self.settings.google_maps_api_key.lower():
            static_url = (
                "https://maps.googleapis.com/maps/api/staticmap"
                f"?size=800x400&zoom=9&markers=color:green|{quote_plus(district + ', Maharashtra')}"
                f"&key={self.settings.google_maps_api_key}"
            )

        return MapContextResponse(
            district=district,
            google_maps_search_url=search_url,
            static_map_url=static_url,
        )
