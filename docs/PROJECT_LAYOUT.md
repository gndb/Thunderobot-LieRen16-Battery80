# Battery80 文档导航

[中文首页](../README.md) · [English](../README.en.md) · [Windows 预发布版](https://github.com/gndb/Thunderobot-LieRen16-Battery80/releases/tag/v0.2.1)

## 按问题查找

| 我想了解 | 从这里开始 |
| --- | --- |
| 我的猎刃 16 能用吗 | [兼容条件](COMPATIBILITY.md) · [实测参考机](TESTED_MODEL.md) |
| 哪一个 ZIP 里有 EXE，怎样核对下载 | [下载与校验](PUBLICATION.md) · [发布说明](../RELEASE_NOTES.md) |
| 首次怎么开，为什么要管理员权限 | [使用与取消](USAGE.md) · [目录绑定与驱动](DEPLOYMENT.md) · [模拟界面](APPEARANCE.md) |
| 拔插后失效、插电仍放电或出现故障锁 | [故障处理](TROUBLESHOOTING.md) · [电源事件与 Type-C 研究](PROJECT_STATUS.md) |
| 哪些结果有实机证据 | [验收矩阵](VALIDATION.md) · [连续短采样](HOLDING_SAMPLES.json) · [两次独立采样](TESTED_MODEL_SAMPLES.json) |
| Windows 如何与 EC 交互 | [控制链与恢复](ARCHITECTURE.md) · [固定协议](PROTOCOL.md) · [逆向研究方法](TUTORIAL.md) · [资料来源](SOURCES.md) |
| 如何修改、构建和发布 | [开发](DEVELOPMENT.md) · [维护与发布](GITHUB_UPLOAD.md) · [贡献](../CONTRIBUTING.md) · [变更记录](../CHANGELOG.md) |
| 安全或授权问题 | [安全报告](../SECURITY.md) · [原创许可状态](../LICENSE_STATUS.md) · [第三方声明](../THIRD_PARTY_NOTICES.md) |

## 公开源码目录

| 位置 | 作用 |
| --- | --- |
| `portable_entry.py` | 部署确认、模拟和真实面板的统一入口 |
| `tools/` | 面板、状态判断、协议、驱动生命周期、会话恢复与路径检查 |
| `assets/` | 固定哈希的分析依据和两张模拟截图 |
| `drivers/`、`licenses/` | 原签名驱动及第三方许可文本 |
| `docs/` | 使用说明、研究方法、脱敏证据、验证范围和维护流程 |
| `tests/`、`scripts/`、`.github/` | 离线测试、源码审计、构建、持续集成和反馈模板 |
| `evidence/` | 源码只保留目录说明。使用后生成的记录应留在原部署，勿公开或直接删除 |
| `.build/` | 构建时生成，包含依赖、缓存和产物，不提交 |

运行包将程序和依赖放在 `BatteryPanel.exe` 与 `_internal/` 中。开发和测试用源码请从[仓库](https://github.com/gndb/Thunderobot-LieRen16-Battery80)取得。
