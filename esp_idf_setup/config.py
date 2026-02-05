import json
from pathlib import Path

from .utils import normalize_path


def modify_esp_idf_json(
    base_path: str,
    idf_id: str,
    version: str,
    python_path: Path,
    framework_path: Path,
    git_path: Path,
) -> None:
    """Modify esp_idf.json with new configuration."""
    esp_idf_json_path = Path(base_path) / "esp_idf.json"

    if esp_idf_json_path.exists():
        with open(esp_idf_json_path, "r", encoding="utf-8") as f:
            data = json.load(f)
    else:
        data = {
            "$schema": "http://json-schema.org/schema#",
            "$id": "http://dl.espressif.com/dl/schemas/esp_idf",
        }

    data["gitPath"] = normalize_path(git_path)
    data["idfToolsPath"] = normalize_path(base_path)
    data["idfSelectedId"] = idf_id
    data["idfInstalled"] = {
        idf_id: {
            "version": version,
            "python": normalize_path(python_path),
            "path": normalize_path(framework_path) + "/",
        }
    }

    with open(esp_idf_json_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)
