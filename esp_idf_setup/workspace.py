import json
from pathlib import Path


def create_workspace(
    code_dir: Path,
    base_path: str,
    full_version: str,
    framework_path: Path,
    python_path: Path,
    git_path: Path,
    extra_paths: list[str],
    extra_vars: dict[str, str],
) -> None:
    """Generate .code-workspace file for VS Code ESP-IDF extension."""
    workspace_data = {
        "folders": [{"path": "."}],
        "settings": {
            "idf.espIdfPathWin": str(framework_path),
            "idf.pythonBinPathWin": str(python_path),
            "idf.toolsPathWin": str(Path(base_path)),
            "idf.customExtraPaths": ";".join(extra_paths),
            "idf.customExtraVars": extra_vars,
            "idf.gitPathWin": str(git_path),
        },
    }

    ws_file = code_dir / f"idf_{full_version}.code-workspace"
    with open(ws_file, "w", encoding="utf-8") as f:
        json.dump(workspace_data, f, indent="\t", ensure_ascii=False)
