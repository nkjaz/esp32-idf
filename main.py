import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from esp_idf_setup import scanner, utils, config, shortcut, workspace, ps1_generator


def main():
    parser = argparse.ArgumentParser(description="ESP-IDF offline package setup tool")
    parser.add_argument("--path", required=True, help="ESP-IDF base directory (e.g. D:\\esp32-idf\\5.3.3)")
    args = parser.parse_args()

    base_path = str(Path(args.path).resolve())

    # Step 1: Detect version and locate key paths
    print("[1/6] Detecting version...")
    major_minor, full_version, framework_path = scanner.detect_version(base_path)
    python_path = scanner.find_python_env(base_path)
    git_path = scanner.find_git_path(base_path)

    print(f"      Version: {full_version} (major: {major_minor})")
    print(f"      Framework: {framework_path}")
    print(f"      Python: {python_path}")
    print(f"      Git: {git_path}")

    # Step 2: Generate IDF ID
    print("[2/6] Generating IDF ID...")
    idf_id = utils.generate_idf_id(str(framework_path))
    print(f"      ID: {idf_id}")

    # Step 3: Scan tools and build paths
    print("[3/6] Scanning tools...")
    tools_json = scanner.load_tools_json(framework_path)
    extra_paths = scanner.build_extra_paths(base_path, tools_json)
    extra_vars = scanner.build_extra_vars(base_path, tools_json)
    print(f"      Found {len(extra_paths)} tool paths")

    # Step 4: Modify esp_idf.json
    print("[4/6] Modifying esp_idf.json...")
    config.modify_esp_idf_json(base_path, idf_id, major_minor, python_path, framework_path, git_path)
    print("      Done")

    # Step 5: Create tools/ps1/ directory and files
    print("[5/6] Creating tools/ps1/ files...")
    ps1_dir = Path(base_path) / "tools" / "ps1"
    ps1_dir.mkdir(parents=True, exist_ok=True)

    ps1_generator.create_initialize_env_path_ps1(ps1_dir, base_path)
    print("      Created Initialize-env_path.ps1")

    shortcut.create_esp_idf_lnk(ps1_dir, base_path, idf_id, framework_path)
    print("      Created ESP-IDF.lnk")

    shortcut.create_esp_idf_version_lnk(ps1_dir, base_path, full_version)
    print(f"      Created ESP-IDF {full_version}.lnk")

    # Step 6: Create code/ directory and files
    print("[6/6] Creating code/ files...")
    code_dir = Path(base_path).parent / "code"
    code_dir.mkdir(parents=True, exist_ok=True)

    workspace.create_workspace(
        code_dir, base_path, full_version,
        framework_path, python_path, git_path,
        extra_paths, extra_vars,
    )
    print(f"      Created idf_{full_version}.code-workspace")

    shortcut.create_code_shortcut(code_dir, base_path, full_version)
    print(f"      Created ESP-IDF {full_version}.lnk")

    print(f"\nDone! Offline package configured at: {Path(base_path).parent}")


if __name__ == "__main__":
    main()
