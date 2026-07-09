import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from esp_idf_setup import config, eim, ps1_generator, scanner, shortcut, utils, workspace


def detect_mode(base_path: Path, requested_mode: str) -> str:
    if requested_mode != "auto":
        return requested_mode
    if (base_path / "tools" / "eim_idf.json").exists():
        return "eim"
    if (base_path / "frameworks").exists():
        return "legacy"
    raise FileNotFoundError(
        "Cannot detect setup mode. Expected tools/eim_idf.json for EIM mode "
        "or frameworks/ for legacy mode."
    )


def run_legacy(base_path: Path, workspace_file: Path | None = None) -> None:
    base_path_str = str(base_path.resolve())

    print("[legacy 1/6] Detecting version...")
    major_minor, full_version, framework_path = scanner.detect_version(base_path)
    python_path = scanner.find_python_env(base_path_str)
    git_path = scanner.find_git_path(base_path_str)

    print(f"      Version: {full_version} (major: {major_minor})")
    print(f"      Framework: {framework_path}")
    print(f"      Python: {python_path}")
    print(f"      Git: {git_path}")

    print("[legacy 2/6] Generating IDF ID...")
    idf_id = utils.generate_idf_id(str(framework_path))
    print(f"      ID: {idf_id}")

    print("[legacy 3/6] Scanning tools...")
    tools_json = scanner.load_tools_json(framework_path)
    extra_paths = scanner.build_extra_paths(base_path_str, tools_json)
    extra_vars = scanner.build_extra_vars(base_path_str, tools_json)
    print(f"      Found {len(extra_paths)} tool paths")

    print("[legacy 4/6] Modifying esp_idf.json...")
    config.modify_esp_idf_json(base_path_str, idf_id, major_minor, python_path, framework_path, git_path)
    print("      Done")

    print("[legacy 5/6] Creating tools/ps1/ files...")
    ps1_dir = Path(base_path) / "tools" / "ps1"
    ps1_dir.mkdir(parents=True, exist_ok=True)

    ps1_generator.create_initialize_env_path_ps1(ps1_dir, base_path_str)
    print("      Created Initialize-env_path.ps1")

    shortcut.create_esp_idf_lnk(ps1_dir, base_path_str, idf_id, framework_path)
    print("      Created ESP-IDF.lnk")

    shortcut.create_esp_idf_version_lnk(ps1_dir, base_path_str, full_version)
    print(f"      Created ESP-IDF {full_version}.lnk")

    print("[legacy 6/6] Creating workspace files...")
    code_dir = Path(base_path).parent / "code"
    code_dir.mkdir(parents=True, exist_ok=True)

    workspace.create_workspace(
        code_dir, base_path_str, full_version,
        framework_path, python_path, git_path,
        extra_paths, extra_vars,
        workspace_file=workspace_file,
    )
    print(f"      Updated {workspace_file or code_dir / f'idf_{full_version}.code-workspace'}")

    shortcut.create_code_shortcut(code_dir, base_path_str, full_version)
    print(f"      Created ESP-IDF {full_version}.lnk")

    print(f"\nDone! Offline package configured at: {Path(base_path).parent}")


def run_eim(
    base_path: Path,
    version: str | None = None,
    workspace_file: Path | None = None,
    registry_path: Path | None = None,
    skip_registry: bool = False,
) -> None:
    print("[eim 1/4] Reading EIM registry...")
    install = eim.select_install(base_path, version)
    source_registry = eim.eim_json_path(base_path)
    source_data = eim.load_eim_registry(source_registry)
    git_path = Path(source_data.get("gitPath") or "C:/Program Files/Git/cmd/git.exe")
    print(f"      Version: {install.name}")
    print(f"      Framework: {install.framework_path}")
    print(f"      Python: {install.python_path}")
    print(f"      Tools: {install.tools_path}")

    if not skip_registry:
        print("[eim 2/4] Registering version for VS Code ESP-IDF...")
        backup_path = eim.merge_install_into_registry(source_registry, install, registry_path)
        print(f"      Registry: {registry_path or eim.default_registry_path(install)}")
        if backup_path:
            print(f"      Backup: {backup_path}")
    else:
        print("[eim 2/4] Skipping VS Code registry merge")

    print("[eim 3/4] Updating workspace...")
    code_dir = base_path.parent / "code"
    code_dir.mkdir(parents=True, exist_ok=True)
    output_workspace = workspace_file or (code_dir / f"idf_{install.full_version}.code-workspace")
    workspace.create_workspace(
        code_dir,
        str(base_path.resolve()),
        install.full_version,
        install.framework_path,
        install.python_path,
        git_path,
        [],
        {},
        tools_path=install.tools_path,
        workspace_file=output_workspace,
    )
    print(f"      Updated {output_workspace}")

    print("[eim 4/4] Done")
    print(f"\nDone! EIM package configured from: {source_registry}")


def main():
    parser = argparse.ArgumentParser(description="ESP-IDF offline package setup tool")
    parser.add_argument("--path", required=True, help="ESP-IDF base directory or EIM json path")
    parser.add_argument(
        "--mode",
        choices=("auto", "legacy", "eim"),
        default="auto",
        help="Setup mode. auto detects EIM or legacy offline package layout.",
    )
    parser.add_argument("--version", help="ESP-IDF version for EIM mode, e.g. v6.0.2")
    parser.add_argument("--workspace", help="Existing .code-workspace file to update")
    parser.add_argument("--registry", help="EIM registry to update; defaults to <IDF_TOOLS_PATH>/eim_idf.json")
    parser.add_argument("--no-register", action="store_true", help="Do not merge EIM install into VS Code registry")
    args = parser.parse_args()

    base_path = Path(args.path).resolve()
    workspace_file = Path(args.workspace).resolve() if args.workspace else None
    registry_path = Path(args.registry).resolve() if args.registry else None
    mode = detect_mode(base_path, args.mode)

    print(f"Mode: {mode}")
    if mode == "legacy":
        run_legacy(base_path, workspace_file)
    else:
        run_eim(base_path, args.version, workspace_file, registry_path, args.no_register)


if __name__ == "__main__":
    main()
