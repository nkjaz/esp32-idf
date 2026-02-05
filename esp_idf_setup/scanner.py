import json
import re
from pathlib import Path
from typing import Optional


def detect_version(base_path: str) -> tuple[str, str, Path]:
    """
    Detect ESP-IDF version from frameworks directory.
    Returns: (major_minor_version, full_version, framework_path)
    Example: ("5.3", "5.3.3", Path(".../esp-idf-v5.3.3"))
    """
    frameworks_dir = Path(base_path) / "frameworks"
    if not frameworks_dir.exists():
        raise FileNotFoundError(f"Frameworks directory not found: {frameworks_dir}")

    for item in frameworks_dir.iterdir():
        if item.is_dir() and item.name.startswith("esp-idf-v"):
            full_version = item.name.replace("esp-idf-v", "")
            parts = full_version.split(".")
            major_minor = f"{parts[0]}.{parts[1]}" if len(parts) >= 2 else full_version
            return major_minor, full_version, item

    raise FileNotFoundError("No ESP-IDF framework found in frameworks directory")


def find_python_env(base_path: str) -> Path:
    """Find Python executable in virtual environment."""
    python_env_dir = Path(base_path) / "python_env"
    if not python_env_dir.exists():
        raise FileNotFoundError(f"Python env directory not found: {python_env_dir}")

    for item in python_env_dir.iterdir():
        if item.is_dir() and item.name.startswith("idf"):
            python_exe = item / "Scripts" / "python.exe"
            if python_exe.exists():
                return python_exe

    raise FileNotFoundError("Python executable not found in python_env")


def find_git_path(base_path: str) -> Path:
    """Find Git executable."""
    git_base = Path(base_path) / "tools" / "idf-git"
    if not git_base.exists():
        raise FileNotFoundError(f"Git directory not found: {git_base}")

    for version_dir in git_base.iterdir():
        if version_dir.is_dir():
            git_exe = version_dir / "cmd" / "git.exe"
            if git_exe.exists():
                return git_exe

    raise FileNotFoundError("Git executable not found")


def load_tools_json(framework_path: Path) -> dict:
    """Load tools.json from ESP-IDF framework."""
    tools_json_path = framework_path / "tools" / "tools.json"
    if not tools_json_path.exists():
        raise FileNotFoundError(f"tools.json not found: {tools_json_path}")

    with open(tools_json_path, "r", encoding="utf-8") as f:
        return json.load(f)


def _find_tool_version_dir(tool_base: Path) -> Optional[Path]:
    """Find the version directory for a tool."""
    if not tool_base.exists():
        return None
    for item in tool_base.iterdir():
        if item.is_dir():
            return item
    return None


def build_extra_paths(base_path: str, tools_json: dict) -> list[str]:
    """
    Build list of tool paths based on tools.json export_paths.
    Scans actual directory structure to find installed versions.
    """
    base = Path(base_path)
    tools_dir = base / "tools"
    paths = []

    for tool in tools_json.get("tools", []):
        tool_name = tool.get("name", "")
        export_paths = tool.get("export_paths", [])

        if not export_paths:
            continue

        tool_base = tools_dir / tool_name
        version_dir = _find_tool_version_dir(tool_base)

        if version_dir is None:
            continue

        for export_path in export_paths:
            if isinstance(export_path, list):
                full_path = version_dir
                for segment in export_path:
                    if segment:
                        full_path = full_path / segment
                if full_path.exists():
                    paths.append(str(full_path).replace("/", "\\"))

    return paths


def build_extra_vars(base_path: str, tools_json: dict) -> dict[str, str]:
    """
    Build extra environment variables based on tools.json export_vars.
    """
    base = Path(base_path)
    tools_dir = base / "tools"
    extra_vars = {}

    for tool in tools_json.get("tools", []):
        tool_name = tool.get("name", "")
        export_vars_def = tool.get("export_vars", {})

        if not export_vars_def:
            continue

        tool_base = tools_dir / tool_name
        version_dir = _find_tool_version_dir(tool_base)

        if version_dir is None:
            continue

        for var_name, var_template in export_vars_def.items():
            var_value = var_template.replace("${TOOL_PATH}", str(version_dir))
            var_value = var_value.replace("/", "\\")
            extra_vars[var_name] = var_value

    return extra_vars
