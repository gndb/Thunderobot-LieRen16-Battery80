# 反馈与贡献

- [报告问题](https://github.com/gndb/Thunderobot-LieRen16-Battery80/issues/new?template=bug_report.md) 时，请注明是模拟、源码运行还是便携版实机。说明最后一次有效的 EC 回读，以及其后是否关窗、拔插、睡眠或重启。
- [提供机型资料](https://github.com/gndb/Thunderobot-LieRen16-Battery80/issues/new?template=compatibility.md) 时，请先对照[兼容条件](docs/COMPATIBILITY.md)和[实测记录](docs/TESTED_MODEL.md)。没有读到的字段可以填“未知”，无需为填表进行实机试验。
- 涉及未授权控制、恢复故障或敏感信息时，请先阅读[安全报告指南](SECURITY.md)。

## 提交改动

原创源码[尚未指定开源许可证](LICENSE_STATUS.md)，贡献前请与维护者确认授权范围。欢迎改进文档、离线测试、界面和构建流程。请说明改动解决的问题、验证方法和未覆盖的场景。

1. 按[开发流程](docs/DEVELOPMENT.md)验证原始源码并运行离线测试。修改界面请检查读取失败时清空旧状态、禁用按钮、正常关闭和高 DPI 布局。
2. 涉及机型或协议时，提供与具体版本匹配的入口、参数、实际消费者、回读、恢复和存储范围证据。禁止移除身份、签名、哈希、目录及故障保护。未经明确授权不要访问实机。
3. 人工检查差异，按需刷新源码清单，重新校验和测试。避免提交固件、OEM 软件、原始日志、私有目录、设备序列号、凭据和未经授权的第三方材料。请勿为通过检查而删除错误日志或修改许可原文。
