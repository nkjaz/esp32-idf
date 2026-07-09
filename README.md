# ESP-IDF Offline Setup Tool

Windows 平台 ESP-IDF 离线安装包配置工具。

## 功能

自动配置 ESP-IDF 离线安装包的开发环境，支持两种模式：

- `legacy`：旧版离线包结构，适用于 `5.x` 这类 `frameworks/ + python_env/ + tools/` 安装包。
- `eim`：新版 EIM 结构，适用于 `6.x` 这类 `tools/eim_idf.json + vX.X.X/esp-idf` 安装包。
- `auto`：默认模式，自动判断使用 `legacy` 还是 `eim`。

旧版模式会：

1. 检测 ESP-IDF 版本和关键路径
2. 生成唯一的 IDF ID
3. 扫描工具链并构建环境变量
4. 修改 `esp_idf.json` 配置
5. 创建 PowerShell 初始化脚本和快捷方式
6. 生成 VS Code workspace 文件

新版 EIM 模式会：

1. 读取 `<base_path>/tools/eim_idf.json`
2. 按版本选择一个 ESP-IDF 安装项
3. 合并到 VS Code ESP-IDF 扩展默认读取的 EIM 注册表
4. 更新或生成 `.code-workspace`

## 使用方法

```bash
python main.py --path <ESP-IDF基础目录>
```

旧版离线包示例：
```bash
python main.py --path "C:\ESP-IDF-Offline\5.5.4" --mode legacy
```

新版 EIM 示例：
```bash
python main.py --path "C:\ESP-IDF-Offline\6.0.2" --mode eim --version v6.0.2
```

更新指定工程 workspace：
```bash
python main.py --path "C:\ESP-IDF-Offline\6.0.2" --mode eim --version v6.0.2 --workspace "C:\Users\Administrator\Desktop\worksapce\esp32\project\steering wheel\steering_wheel.code-workspace"
```

只更新 workspace，不合并 VS Code EIM 注册表：
```bash
python main.py --path "C:\ESP-IDF-Offline\6.0.2" --mode eim --version v6.0.2 --workspace "C:\path\to\project.code-workspace" --no-register
```

## 目录结构要求：legacy

ESP-IDF 离线安装包应包含以下结构：
```
<base_path>/
├── esp_idf.json
├── frameworks/
│   └── esp-idf-vX.X.X/
├── python_env/
└── tools/
```

## 目录结构要求：eim

EIM 离线安装包应包含以下结构：
```
<base_path>/
├── tools/
│   └── eim_idf.json
└── vX.X.X/
    └── esp-idf/
```

## 输出

legacy 模式运行后生成：
- `<base_path>/tools/ps1/Initialize-env_path.ps1`
- `<base_path>/tools/ps1/ESP-IDF.lnk`
- `<base_path>/../code/idf_<version>.code-workspace`
- 对应的桌面快捷方式

eim 模式运行后会：
- 更新 VS Code ESP-IDF 扩展默认读取的 `<IDF_TOOLS_PATH>/eim_idf.json`
- 如指定 `--workspace`，更新该 workspace 中的 ESP-IDF 路径
- 如未指定 `--workspace`，生成 `<base_path>/../code/idf_<version>.code-workspace`

## 依赖

- Python 3.x
- pywin32 (用于创建 Windows 快捷方式)

## License

MIT
