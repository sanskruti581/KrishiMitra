from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path

try:
    from .config import MLConfig
except ImportError:  # pragma: no cover - script execution fallback
    from config import MLConfig


def export_artifacts(destination: str | Path) -> dict[str, object]:
    config = MLConfig()
    destination_path = Path(destination)
    destination_path.mkdir(parents=True, exist_ok=True)

    exported_files: list[str] = []
    for artifact_name in (config.xgb_model_name, config.lstm_model_name, config.metadata_name):
        source = config.artifacts_dir / artifact_name
        if not source.exists():
            continue
        target = destination_path / artifact_name
        shutil.copy2(source, target)
        exported_files.append(str(target))

    manifest = {
        "destination": str(destination_path),
        "exported_files": exported_files,
    }
    (destination_path / "export_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description="Export ML artifacts for backend inference")
    parser.add_argument("--destination", default=None, help="Output directory for packaged artifacts")
    args = parser.parse_args()
    config = MLConfig()
    destination = args.destination or config.project_root / "backend" / "app" / "ml" / "artifacts"
    manifest = export_artifacts(destination)
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
