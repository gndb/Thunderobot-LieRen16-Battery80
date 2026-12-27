# 雷神猎刃 16 Battery80

[English](README.en.md) · [实测机型](docs/TESTED_MODEL.md) · [使用与恢复](docs/USAGE.md) · [常见问题](docs/TROUBLESHOOTING.md) · [文档导航](docs/PROJECT_LAYOUT.md)

在 Windows 上查看电池功率、供电来源和 EC 回读状态，启用或取消雷神猎刃 16（THUNDEROBOT LieRen 16 / R16）的原厂 **80% 电池维护**。程序正常退出后不在后台运行。

**[下载 Windows x64 便携版 · v0.2.1 预发布 · 12.3 MiB](https://github.com/gndb/Thunderobot-LieRen16-Battery80/releases/download/v0.2.1/Battery80-NLYA-v0.2.1-Windows-x64.zip)**　[发布页](https://github.com/gndb/Thunderobot-LieRen16-Battery80/releases/tag/v0.2.1)　[校验下载](docs/PUBLICATION.md)

> [!IMPORTANT]
> **先核对主板和固件。** 仅支持 `THUNDEROBOT / NLYA`、BIOS `TP181`、EC `IT5570 rev07 / C009A0` 这一组合。仅商品名或 CPU 相同无法确认兼容。
>
> **高于 80% 时可能主动放电。** 即使插着电，电脑也可能转为电池供电，性能可能下降。如果需要一直由适配器供电，请先等电量自然降到目标以下。
>
> **重新插电后请检查。** 关窗本身不会取消维护。原机实测拔插电源后策略被清除，充电恢复。重新接电、唤醒或重启后，请打开面板核对，确认已关闭且无故障时再手动开启。

## 第一次使用

1. 完整解压 `Battery80-NLYA-v0.2.1-Windows-x64.zip` 到固定的可写目录，保留 `_internal` 和 `drivers`。双击 `BatteryPanel.exe`。无需另装 Python、PowerShell 7 或导入 ROM。GitHub 的 **Code → Download ZIP** 只含源码。
2. 想先看界面，点 **查看模拟演示**，无需驱动。操作真机前，请阅读[权限与目录绑定](docs/DEPLOYMENT.md)。确认目录和临时签名驱动登记后，点 **打开真实面板** 并通过 UAC。此时先读状态。
3. 接好适配器，点 **开启 80% 维护**。以面板显示的 **EC 回读** 为准。高电量时会另行提示主动放电。
4. 要恢复原厂正常充电，从同一目录重新打开，点 **取消维护**，确认回读已关闭。出现故障锁请[保留记录并排查](docs/TROUBLESHOOTING.md)。

![黑金面板模拟演示，展示电量、EC 目标和充放电功率](assets/preview-holding.png)

*图为 v0.2.1 模拟数据。界面中的「关闭窗口后继续保持」指正常退出不会发送取消命令。*

## 目前验证到了哪一步

| 范围 | 结果 |
| --- | --- |
| [参考机 R16 · i9-13900HX](docs/TESTED_MODEL.md) | 原机已验证设置、三次回读、取消和关窗再打开。曾在 80% 观察到约一分钟内功率为 0 W、容量稳定。 |
| [拔插电源](docs/PROJECT_STATUS.md) | 原机维护状态从启用回到默认，约 93% 时恢复充电。程序完全退出后不会自动重设。 |
| [v0.2.1 便携包](docs/VALIDATION.md) | 已做离线自检和模拟界面验证。新部署实机控制、两轮完整充电、连续 30 分钟保持和睡眠、重启保持仍待验证。 |

目标固定为 80%，无法单独设定 75% 回充点。程序不刷写 BIOS 或 EC。真实面板需要管理员权限，临时加载签名驱动，正常退出时清理。应用 EXE 本身未签名。

## 继续阅读

- **使用与排障**　[兼容条件](docs/COMPATIBILITY.md) · [状态与取消](docs/USAGE.md) · [界面预览](docs/APPEARANCE.md) · [问题反馈](https://github.com/gndb/Thunderobot-LieRen16-Battery80/issues/new/choose)
- **研究与验证**　[控制链](docs/ARCHITECTURE.md) · [协议证据](docs/PROTOCOL.md) · [研究方法](docs/TUTORIAL.md) · [验证矩阵](docs/VALIDATION.md)
- **开发与维护**　[构建和测试](docs/DEVELOPMENT.md) · [持续集成](https://github.com/gndb/Thunderobot-LieRen16-Battery80/actions/workflows/tests.yml) · [贡献指南](CONTRIBUTING.md) · [安全报告](SECURITY.md) · [变更记录](CHANGELOG.md)

[原创许可待指定](LICENSE_STATUS.md) · [第三方声明](THIRD_PARTY_NOTICES.md) · [发布说明](RELEASE_NOTES.md)
