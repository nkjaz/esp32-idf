from pathlib import Path


def create_initialize_env_path_ps1(ps1_dir: Path, base_path: str) -> None:
    """Generate Initialize-env_path.ps1 script."""
    base_win = str(Path(base_path)).replace("/", "\\")
    content = (
        "chcp 65001\n"
        f'$env:IDF_TOOLS_PATH="{base_win}"\n'
        "$env:IDF_TOOLS_PATH\n"
        'Write-Host "\u73af\u5883\u53d8\u91cf\u5df2\u7ecf\u8bbe\u7f6e" -ForegroundColor Green\n'
        "& '.\\ESP-IDF.lnk'\n"
        "$host.SetShouldExit(0)\n"
    )
    ps1_file = ps1_dir / "Initialize-env_path.ps1"
    with open(ps1_file, "w", encoding="utf-8-sig") as f:
        f.write(content)
