# THUNDEROBOT LieRen 16 Battery80

[简体中文](README.md) · [Tested machine](docs/TESTED_MODEL.md) · [Known limits](docs/PROJECT_STATUS.md) · [Documentation](docs/PROJECT_LAYOUT.md)

A Windows panel for the OEM **80% battery maintenance** policy on the THUNDEROBOT LieRen 16 (雷神猎刃16 / R16). Check the embedded controller (EC) state, battery level, power source and charge rates. The app exits fully when closed normally.

**[Download Windows x64 · v0.2.1 pre-release · 12.3 MiB](https://github.com/gndb/Thunderobot-LieRen16-Battery80/releases/download/v0.2.1/Battery80-NLYA-v0.2.1-Windows-x64.zip)** · [Release page](https://github.com/gndb/Thunderobot-LieRen16-Battery80/releases/tag/v0.2.1) · [ZIP checksums](https://github.com/gndb/Thunderobot-LieRen16-Battery80/releases/download/v0.2.1/SHA256SUMS.txt)

> [!IMPORTANT]
> **Check the full hardware combination.** The board must report `THUNDEROBOT / NLYA`, BIOS `TP181` and EC `IT5570 rev07 / C009A0`. Matching the product name or CPU alone is insufficient.
>
> **Above 80%, the OEM policy can actively discharge the battery** even with AC connected. Performance may drop. If you need uninterrupted AC power, wait until the battery has naturally fallen below the target.
>
> **Check again after reconnecting AC.** A normal close leaves the policy alone. Unplugging and reconnecting cleared it on the reference machine. After reconnecting, waking or rebooting, reopen the panel and check the EC state. Enable it again only if disabled and no fault is present.

## Get started with the Chinese interface

1. Extract the entire Windows ZIP to a permanent, writable folder. Keep `_internal` and `drivers` with `BatteryPanel.exe`. The GitHub **Code → Download ZIP** archive contains source only. No separate Python installation, PowerShell 7 or ROM import is required.
2. Double-click `BatteryPanel.exe`. Choose **查看模拟演示** for a driver-free demo. For live use, confirm the folder and temporary driver registration, choose **打开真实面板** and approve UAC. The panel reads state on startup.
3. Connect AC, select **开启 80% 维护** and check **EC 回读** for confirmation. Above 80% the app asks you to acknowledge active discharge.
4. To restore normal charging, reopen from the same directory, select **取消维护** and confirm **维护已关闭**. If control is locked, preserve the local logs. Do not delete them or retry an uncertain operation.

![Simulated view of the battery panel with EC target and power readings](assets/preview-holding.png)

*The screenshot shows simulated data. The close-window text describes normal exit only.*

## Evidence and limits

The reference R16 (Intel Core i9-13900HX) completed enable, read-back, cancellation and a close/reopen check on the original installation. A short observation recorded stable capacity and 0 W at 80%. After a separate AC reconnection the battery resumed charging at about 93%. There is no background process to reapply the setting.

The target is fixed at 80% with no independent 75% restart threshold. The portable release passed offline and simulated checks. Live control in a fresh deployment, two full charging runs, a continuous 30-minute hold, and persistence through sleep or reboot remain unverified.

Live use requires administrator access for a temporary signed driver, which is cleaned up on normal exit. The application EXE itself is unsigned. No BIOS or EC firmware is distributed or flashed. The bundled analysis record cannot verify the entire running EC image.

[Validation](docs/VALIDATION.md) · [Troubleshooting](docs/TROUBLESHOOTING.md) · [Report an issue](https://github.com/gndb/Thunderobot-LieRen16-Battery80/issues/new/choose) · [Build and test](docs/DEVELOPMENT.md) · [CI](https://github.com/gndb/Thunderobot-LieRen16-Battery80/actions/workflows/tests.yml) · [License status](LICENSE_STATUS.md) · [Third-party notices](THIRD_PARTY_NOTICES.md)
