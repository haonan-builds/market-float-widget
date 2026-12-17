[English](README.md) · [简体中文](README_CN.md)

# Market Float Widget

**在桌面一角查看实时行情。**

工作时让自选列表保持可见，随时打开迷你 K 线或设置本地价格提醒。

Windows x64 · 开源 · Binance、Bitget、OKX

**[↓ 下载 Windows 版](https://github.com/haonan-builds/market-float-widget/releases)** · [查看发行版本](https://github.com/haonan-builds/market-float-widget/releases)

![Market Float Widget 暗色自选列表](docs/screenshots/main-dark.png)

## 下载与快速开始

1. 打开 [Releases](https://github.com/haonan-builds/market-float-widget/releases)，从已发布版本的附件下载 Windows x64 ZIP。
2. 完整解压 ZIP，运行与 `_internal` 同级的 `Market-Float-Widget.exe`。便携包自带 Python 运行环境。
3. 选择交易所和市场后添加交易标的。双击自选行打开 K 线，右键设置价格提醒。

通过系统托盘恢复窗口或退出程序。自选与设置保存在本地。

## 产品预览

![浅色自选列表](docs/screenshots/main-light.png)

![暗色迷你 K 线窗口](docs/screenshots/kline-dark.png)

## 功能

- 紧凑的置顶行情浮窗，支持浅色和暗色主题。
- 迷你 K 线，可切换时间周期。
- 本地价格提醒，绑定具体标的和市场。
- 实时更新中断时可使用 REST 行情兜底，并提示数据过期。

## 支持的交易所与市场

| 交易所 | 市场 |
| --- | --- |
| Binance | 现货、已支持的 USDT 永续及 TradFi 永续 |
| Bitget | 现货、已支持的 USDT 永续，含 RWA 合约 |
| OKX | 现货和 USDT SWAP |

## 已知限制

- 当前为 Windows x64 Beta，行情可用性取决于交易所端点与网络环境。
- 在部分 Windows 静态代理配置下，打开 K 线或切换周期时，代理绕过规则所需的主机名解析可能耗时数秒。
- 股票或 ETF 挂钩永续展示的是交易所衍生品报价。项目独立于交易所，提供行情查看与本地提醒，无下单功能。

## 反馈与问题

[提交 Issue](https://github.com/haonan-builds/market-float-widget/issues) 时请附上版本、交易所、市场、原生标的 ID 和复现步骤。如有截图或日志，请先脱敏。

## 开源与许可证

项目源码采用 [MIT 许可证](LICENSE)。有关 Qt、PySide6 等依赖，请查阅[构建指南](BUILD.md)、[分发说明](DISTRIBUTION.md)、[第三方声明](THIRD_PARTY_NOTICES.md)与[对应源码说明](CORRESPONDING_SOURCE.md)。发行页提供同版本的合规与源码附件。
