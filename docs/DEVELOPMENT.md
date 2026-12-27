# 开发、测试与构建

[项目结构](PROJECT_LAYOUT.md) · [贡献指南](../CONTRIBUTING.md) · [发布检查表](GITHUB_UPLOAD.md) · [Windows CI](https://github.com/gndb/Thunderobot-LieRen16-Battery80/actions/workflows/tests.yml)

## 运行离线测试

使用 Windows x64 和带 Tcl/Tk 的 64 位 Python 3.12。从公开源码根目录执行。测试使用模拟 EC 与服务，不需要管理员权限、真实电池或安装打包依赖。

```powershell
python -B scripts/verify_release.py
python -B -m unittest discover -s tests -p 'test_*.py'
```

看界面可用 `python -B portable_entry.py --preview`。应用入口是 `portable_entry.py`。历史查询和试验模块只提供可复用代码，不要逐个启动 `tools/` 下的脚本。

## 维护源码清单

默认校验检查文件集合、逐文件 SHA-256、固定驱动与分析记录、Python 语法、Markdown 本地链接和部分隐私特征。首次检出就校验失败时，先排查换行转换、缺失文件或被改写的下载包，勿直接重建清单。

提交有意修改时，先检查跟踪与未跟踪文件，确认每个差异都应公开。清单工具扫描工作目录，包括未跟踪的普通文件。`.gitignore` 和自动审计无法识别所有敏感内容。

```powershell
git status --short --untracked-files=all
git diff --check
python -B scripts/verify_release.py --audit-only
```

确认审计通过且差异符合预期后，执行下面的命令。任何一步失败都应先排查原因。

```powershell
python -B scripts/verify_release.py --update-manifest
git diff -- SHA256SUMS.txt
python -B scripts/verify_release.py
python -B -m unittest discover -s tests -p 'test_*.py'
```

- `--audit-only` 不比较冻结清单，也不修改文件。仅显式指定 `--update-manifest` 才会在审计通过后写入源码清单。
- 清单采用 UTF-8 和 LF，按相对路径排序，排除自身。原始源码、策略记录及第三方许可保留原字节。不要对全仓库做无差别换行转换。
- 提交时逐项选择公开文件，连同新清单一起审查。在干净检出中重复默认校验和测试。清单变更不会更新 GitHub Release 附件。

## 生成独立运行目录

在没有 `.build/` 的干净源码目录中执行。构建脚本先校验完整源码、环境、版本与配套文件列表，再用锁定的 wheel 和哈希安装构建依赖。首次构建通常需要联网。如果已有与 `build-requirements.txt` 匹配的 wheel，可在当前进程设置 `PIP_NO_INDEX=1` 和 `PIP_FIND_LINKS` 指向该目录。

```powershell
python -B scripts/build_runtime.py
```

缓存、临时文件和依赖放在 `.build/`。脚本保留已有构建目录。默认生成 **`.build/dist/BatteryPanel/` 整个文件夹**，不自动压缩、启动真实面板或上传。PyInstaller 使用 `onedir`、`windowed` 和 `noupx`。源码模式子进程调用 Python，冻结模式通过相同的 EXE 和 `PYINSTALLER_RESET_ENVIRONMENT=1` 启动独立子进程。

构建后再次核对源码清单、内嵌策略文件以及 `SUPPORT_FILES` 中的每个文件。变更 `docs/`、`licenses/`、`assets/` 或 `drivers/` 的文件集合时，必须单独审查复制列表。构建生成的 `RELEASE_VALIDATION.json` 标注本地重建尚未验收。Python、Tk 与构建环境差异可能改变二进制哈希。

## 独立验证

保留干净产物，再复制到独立测试目录。进入测试副本，用普通用户权限逐项自检。日志会写入测试副本。

| 参数 | 期望结果 |
| --- | --- |
| `--self-test` | 核对分析文件、驱动文件和独立子进程，退出码 0 |
| `--setup-smoke` | 启动页能显示，未绑定时真实启动按钮默认禁用，退出码 0 |
| `--preview-smoke` | 模拟界面能加载和退出，退出码 0 |

自检不证明实际绑定、驱动签名、硬件兼容或充电行为。发布材料不得来自使用过的测试目录。[验收边界](VALIDATION.md) · [PyInstaller 参数](https://pyinstaller.org/en/stable/usage.html) · [运行路径](https://pyinstaller.org/en/stable/runtime-information.html) · [子进程](https://pyinstaller.org/en/stable/advanced-topics.html#independent-subprocesses-and-process-restarting)
