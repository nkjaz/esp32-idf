import json
import re
from pathlib import Path


def _load_jsonc(path: Path) -> dict:
    """Load a VS Code JSON/JSONC file with common trailing commas."""
    text = path.read_text(encoding="utf-8-sig")
    text = re.sub(r"//.*", "", text)
    text = re.sub(r",\s*([}\]])", r"\1", text)
    return json.loads(text)


def update_workspace_settings(workspace_file: Path, settings: dict) -> None:
    """Update or create a VS Code .code-workspace file without changing folders."""
    if workspace_file.exists():
        workspace_data = _load_jsonc(workspace_file)
    else:
        workspace_data = {"folders": [{"path": "."}], "settings": {}}

    workspace_data.setdefault("folders", [{"path": "."}])
    workspace_data.setdefault("settings", {})
    workspace_data["settings"].update(settings)

    with open(workspace_file, "w", encoding="utf-8") as f:
        json.dump(workspace_data, f, indent=4, ensure_ascii=False)
        f.write("\n")


def create_workspace(
    code_dir: Path,
    base_path: str,
    full_version: str,
    framework_path: Path,
    python_path: Path,
    git_path: Path,
    extra_paths: list[str],
    extra_vars: dict[str, str],
    tools_path: Path | None = None,
    workspace_file: Path | None = None,
) -> None:
    """Generate .code-workspace file for VS Code ESP-IDF extension."""
    settings = {
        "idf.currentSetup": str(framework_path),
        "idf.espIdfPathWin": str(framework_path),
        "idf.pythonBinPathWin": str(python_path),
        "idf.toolsPathWin": str(tools_path or Path(base_path)),
        "idf.customExtraPaths": ";".join(extra_paths),
        "idf.customExtraVars": extra_vars,
        "idf.gitPathWin": str(git_path),
    }

    ws_file = workspace_file or (code_dir / f"idf_{full_version}.code-workspace")
    update_workspace_settings(ws_file, settings)
