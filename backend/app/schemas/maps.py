from __future__ import annotations

from pydantic import BaseModel


class MapContextResponse(BaseModel):
    district: str
    google_maps_search_url: str
    static_map_url: str | None
