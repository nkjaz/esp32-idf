import json
import shutil
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class EimInstall:
    """Selected ESP-IDF installation from an EIM registry."""

    entry: dict[str, Any]
    source_json: Path

    @property
    def id(self) -> str:
        return str(self.entry["id"])

    @property
    def name(self) -> str:
        return str(self.entry["name"])

    @property
    def full_version(self) -> str:
        return self.name[1:] if self.name.startswith("v") else self.name

    @property
    def major_minor(self) -> str:
        parts = self.full_version.split(".")
        return ".".join(parts[:2]) if len(parts) >= 2 else self.full_version

    @property
    def framework_path(self) -> Path:
        return Path(self.entry["path"])

    @property
    def python_path(self) -> Path:
        return Path(self.entry["python"])

    @property
    def tools_path(self) -> Path:
        return Path(self.entry["idfToolsPath"])

    @property
    def activation_script(self) -> Path | None:
        script = self.entry.get("activationScript")
        return Path(script) if script else None


def eim_json_path(base_path: str | Path) -> Path:
    """Return the EIM registry path for a base directory or a direct JSON path."""
    path = Path(base_path)
    if path.is_file():
        return path
    return path / "tools" / "eim_idf.json"


def load_eim_registry(path: str | Path) -> dict[str, Any]:
    registry_path = eim_json_path(path)
    if not registry_path.exists():
        raise FileNotFoundError(f"EIM registry not found: {registry_path}")

    with open(registry_path, "r", encoding="utf-8-sig") as f:
        data = json.load(f)

    installed = data.get("idfInstalled")
    if not isinstance(installed, list):
        raise ValueError(f"Invalid EIM registry: {registry_path}")
    return data


def select_install(path: str | Path, version: str | None = None) -> EimInstall:
    registry_path = eim_json_path(path)
    data = load_eim_registry(registry_path)
    installed = data["idfInstalled"]

    if version:
        wanted = version if version.startswith("v") else f"v{version}"
        for entry in installed:
            if entry.get("name") == wanted or str(entry.get("path", "")).endswith(wanted + "\\esp-idf"):
                return EimInstall(entry, registry_path)
        raise ValueError(f"ESP-IDF {wanted} not found in {registry_path}")

    selected_id = data.get("idfSelectedId")
    for entry in installed:
        if entry.get("id") == selected_id:
            return EimInstall(entry, registry_path)

    if len(installed) == 1:
        return EimInstall(installed[0], registry_path)

    names = ", ".join(str(entry.get("name", "<unknown>")) for entry in installed)
    raise ValueError(f"Multiple EIM installs found ({names}); pass --version")


def default_registry_path(install: EimInstall) -> Path:
    return install.tools_path / "eim_idf.json"


def merge_install_into_registry(
    source_registry_path: str | Path,
    install: EimInstall,
    target_registry_path: str | Path | None = None,
) -> Path | None:
    """Merge one EIM installation into the registry used by VS Code ESP-IDF."""
    source_data = load_eim_registry(source_registry_path)
    target_path = Path(target_registry_path) if target_registry_path else default_registry_path(install)
    target_path.parent.mkdir(parents=True, exist_ok=True)

    backup_path = None
    if target_path.exists():
        timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        backup_path = target_path.with_name(f"{target_path.name}.bak-{timestamp}")
        shutil.copy2(target_path, backup_path)
        with open(target_path, "r", encoding="utf-8-sig") as f:
            target_data = json.load(f)
    else:
        target_data = {
            "gitPath": source_data.get("gitPath", ""),
            "idfInstalled": [],
            "idfSelectedId": "",
            "eimPath": source_data.get("eimPath", ""),
            "version": source_data.get("version", "2.0"),
        }

    existing = [
        entry
        for entry in target_data.get("idfInstalled", [])
        if entry.get("id") != install.id
        and entry.get("name") != install.name
        and entry.get("path") != install.entry.get("path")
    ]

    target_data["gitPath"] = source_data.get("gitPath", target_data.get("gitPath", ""))
    target_data["idfInstalled"] = existing + [install.entry]
    target_data["idfSelectedId"] = install.id
    target_data["eimPath"] = target_data.get("eimPath") or source_data.get("eimPath", "")
    target_data["version"] = source_data.get("version", target_data.get("version", "2.0"))

    with open(target_path, "w", encoding="utf-8") as f:
        json.dump(target_data, f, indent=2)
        f.write("\n")

    return backup_path
