from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class ArtifactMetadata:
    model_version: str = "historical-fallback-v1"
    artifact_path: Path | None = None
    extras: dict[str, str] = field(default_factory=dict)


class ArtifactLoader:
    def __init__(self, search_paths: list[Path] | None = None) -> None:
        base_dir = Path(__file__).resolve().parent
        repo_root = Path(__file__).resolve().parents[3]
        self.search_paths = search_paths or [
            base_dir / "artifacts" / "model_metadata.json",
            repo_root / "ml" / "artifacts" / "model_metadata.json",
        ]

    def load_metadata(self) -> ArtifactMetadata:
        for path in self.search_paths:
            if not path.exists():
                continue
            try:
                payload = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                continue
            return ArtifactMetadata(
                model_version=str(payload.get("model_version", "historical-fallback-v1")),
                artifact_path=path,
                extras={str(key): str(value) for key, value in payload.items()},
            )
        return ArtifactMetadata()
