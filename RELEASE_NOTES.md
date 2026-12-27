# Battery80 v0.2.1 · 雷神猎刃 16 / THUNDEROBOT LieRen 16

**[下载 Windows x64 便携版（12.3 MiB）](https://github.com/gndb/Thunderobot-LieRen16-Battery80/releases/download/v0.2.1/Battery80-NLYA-v0.2.1-Windows-x64.zip)** · [SHA-256](https://github.com/gndb/Thunderobot-LieRen16-Battery80/releases/download/v0.2.1/SHA256SUMS.txt) · [English](https://github.com/gndb/Thunderobot-LieRen16-Battery80/blob/main/README.en.md)

这是预发布版。仅支持 `THUNDEROBOT / NLYA`、BIOS `TP181`、EC `IT5570 rev07 / C009A0`。请先对照[实测机型](docs/TESTED_MODEL.md)。

**使用前请注意**

- 高于 80% 时，原厂策略可能主动放电，插着电也可能出现电池供电和性能下降。
- 正常关窗不会主动取消维护。原机已复现拔插电源后策略清除。重新接电、唤醒或重启后请打开面板检查，确认已关闭且无故障时再手动开启。程序退出后不在后台运行。
- 要恢复正常充电，请在原目录打开面板，点 **取消维护** 并确认 EC 回读已关闭。[使用与恢复](docs/USAGE.md) · [故障处理](docs/TROUBLESHOOTING.md)

## 安装与启动

完整解压 `Battery80-NLYA-v0.2.1-Windows-x64.zip`，保留 `_internal` 和 `drivers`，双击 `BatteryPanel.exe`。无需另装 Python、PowerShell 7 或导入 ROM。可以先点 **查看模拟演示**。

真实面板需确认部署目录与临时签名驱动登记，通过 UAC 后先读状态，手动点 **开启 80% 维护** 才启用。应用 EXE 本身未签名。升级前保留并检查旧部署记录，勿绕过故障锁。[部署说明](docs/DEPLOYMENT.md)

## 版本与验证范围

v0.2.1 更新了黑金面板、电量圆环、80% 刻度和诊断详情。控制协议、身份白名单、签名和哈希校验、故障锁与监督恢复逻辑沿用原设计。

发布包通过离线自检与模拟启动。原机曾完成设置、回读、取消和短时保持观察。新部署实机控制、完整充电周期、连续 30 分钟保持和睡眠、重启保持仍待验证。[验证矩阵](docs/VALIDATION.md) · [项目进展](docs/PROJECT_STATUS.md)

`Battery80-NLYA-v0.2.1-Source.zip` 是发布时的源码快照。最新文档与构建工具见 [main 分支](https://github.com/gndb/Thunderobot-LieRen16-Battery80)。后续说明修订沿用原始附件和校验值。
