from pathlib import Path

import pythoncom
from win32com.client import Dispatch


def create_shortcut(
    shortcut_path: str,
    target_path: str,
    arguments: str = "",
    working_directory: str = "",
    description: str = "",
) -> None:
    """Create a Windows shortcut (.lnk) file."""
    pythoncom.CoInitialize()
    try:
        shell = Dispatch("WScript.Shell")
        shortcut = shell.CreateShortCut(shortcut_path)
        shortcut.TargetPath = target_path
        shortcut.Arguments = arguments
        shortcut.WorkingDirectory = working_directory
        shortcut.Description = description
        shortcut.save()
    finally:
        pythoncom.CoUninitialize()


def create_esp_idf_lnk(ps1_dir: Path, base_path: str, idf_id: str, framework_path: Path) -> None:
    """Create ESP-IDF.lnk in tools/ps1 directory."""
    shortcut_path = str(ps1_dir / "ESP-IDF.lnk")
    target = r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe"
    init_script = Path(base_path) / "Initialize-Idf.ps1"
    arguments = f'-ExecutionPolicy Bypass -NoExit -File "{init_script}" -IdfId {idf_id}'
    working_dir = str(framework_path)

    create_shortcut(shortcut_path, target, arguments, working_dir, "ESP-IDF Command Prompt")


def create_esp_idf_version_lnk(ps1_dir: Path, base_path: str, version: str) -> None:
    """Create ESP-IDF {version}.lnk in tools/ps1 directory."""
    shortcut_path = str(ps1_dir / f"ESP-IDF {version}.lnk")
    target = r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe"
    init_script = ps1_dir / "Initialize-env_path.ps1"
    arguments = f'-ExecutionPolicy Bypass -NoExit -File "{init_script}"'
    working_dir = str(ps1_dir)

    create_shortcut(shortcut_path, target, arguments, working_dir, f"ESP-IDF {version}")


def create_code_shortcut(code_dir: Path, base_path: str, version: str) -> None:
    """Create ESP-IDF {version}.lnk in code directory (same as ps1 version)."""
    ps1_dir = Path(base_path) / "tools" / "ps1"
    shortcut_path = str(code_dir / f"ESP-IDF {version}.lnk")
    target = r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe"
    init_script = ps1_dir / "Initialize-env_path.ps1"
    arguments = f'-ExecutionPolicy Bypass -NoExit -File "{init_script}"'
    working_dir = str(ps1_dir)

    create_shortcut(shortcut_path, target, arguments, working_dir, f"ESP-IDF {version}")
