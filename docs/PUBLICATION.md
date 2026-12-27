# 下载和校验 v0.2.1 预发布版

[GitHub Release](https://github.com/gndb/Thunderobot-LieRen16-Battery80/releases/tag/v0.2.1) · [使用说明](USAGE.md) · [维护者发布流程](GITHUB_UPLOAD.md)

| 想做什么 | 选择哪一份 |
| --- | --- |
| 在 Windows x64 上使用面板 | [Battery80-NLYA-v0.2.1-Windows-x64.zip](https://github.com/gndb/Thunderobot-LieRen16-Battery80/releases/download/v0.2.1/Battery80-NLYA-v0.2.1-Windows-x64.zip)，12,933,486 字节 |
| 查看发布当时的源码 | [Battery80-NLYA-v0.2.1-Source.zip](https://github.com/gndb/Thunderobot-LieRen16-Battery80/releases/download/v0.2.1/Battery80-NLYA-v0.2.1-Source.zip)，293,347 字节 |
| 查看最新说明、源码和测试 | [main 分支](https://github.com/gndb/Thunderobot-LieRen16-Battery80/tree/main)，与旧版附件可能有差异 |
| 校验两个发布 ZIP | [Release 附件 SHA256SUMS.txt](https://github.com/gndb/Thunderobot-LieRen16-Battery80/releases/download/v0.2.1/SHA256SUMS.txt) |

GitHub 自动生成的 `Source code (zip)` 和 `Source code (tar.gz)` 属于标签快照，不含运行版 EXE。它们的封装和哈希也可能与手工发布的源码 ZIP 不同。

## 在解压前核对运行 ZIP

在下载目录打开 PowerShell。以下命令只读文件。结果应为 `True`。如果不一致，请停止使用并从上面的发布页重新取得文件。

```powershell
$file = '.\Battery80-NLYA-v0.2.1-Windows-x64.zip'
$expected = 'c1161dc83845f66fb830088542a74398e61d1469d48abf529bd19f9738939200'
(Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash -eq $expected
```

同一份 [Release 校验文件](https://github.com/gndb/Thunderobot-LieRen16-Battery80/releases/download/v0.2.1/SHA256SUMS.txt) 还列出了源码附件的校验值。

```text
c1161dc83845f66fb830088542a74398e61d1469d48abf529bd19f9738939200  Battery80-NLYA-v0.2.1-Windows-x64.zip
689bd2b37218566f0ab93c0ff89f852464e6dd3dd3413d3ec6b6808e2a2315ed  Battery80-NLYA-v0.2.1-Source.zip
```

## 三份清单各自校验什么

- **Release 附件**中的 `SHA256SUMS.txt` 校验上面两个压缩包。
- **源码根目录**的 `SHA256SUMS.txt` 校验对应源码快照的文件，排除清单自身。旧源码包应使用它自己随附的清单。
- **运行目录**的 `SHA256SUMS.txt` 校验打包时的文件。首次部署和运行后生成的绑定与日志不在清单内。

哈希相符只说明与给出的文件一致。请同时检查下载来源和[适用机型](COMPATIBILITY.md)。运行包提供原签名驱动、许可与分析记录，不包含 BIOS 或 EC 固件。应用 EXE 未签名。[许可状态](../LICENSE_STATUS.md) · [第三方组件](../THIRD_PARTY_NOTICES.md)
