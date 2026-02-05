# ESP-IDF Offline Setup Tool

Windows 平台 ESP-IDF 离线安装包配置工具。

## 功能

自动配置 ESP-IDF 离线安装包的开发环境：

1. 检测 ESP-IDF 版本和关键路径
2. 生成唯一的 IDF ID
3. 扫描工具链并构建环境变量
4. 修改 `esp_idf.json` 配置
5. 创建 PowerShell 初始化脚本和快捷方式
6. 生成 VS Code workspace 文件

## 使用方法

```bash
python main.py --path <ESP-IDF基础目录>
```

示例：
```bash
python main.py --path "D:\esp32-idf\5.3.3"
```

## 目录结构要求

ESP-IDF 离线安装包应包含以下结构：
```
<base_path>/
├── esp_idf.json
├── frameworks/
│   └── esp-idf-vX.X.X/
├── python_env/
└── tools/
```

## 输出

运行后生成：
- `<base_path>/tools/ps1/Initialize-env_path.ps1`
- `<base_path>/tools/ps1/ESP-IDF.lnk`
- `<base_path>/../code/idf_<version>.code-workspace`
- 对应的桌面快捷方式

## 依赖

- Python 3.x
- pywin32 (用于创建 Windows 快捷方式)

## License

MIT
