# Market Float Widget v0.2.0-beta.1

Windows x64 行情浮窗，支持 Binance 现货、USDT 永续与已支持的 TradFi 永续，Bitget 现货、USDT 永续与已支持的 RWA 永续，以及 OKX 现货和 USDT SWAP。

完整解压后，运行与 _internal 同级的 Market-Float-Widget.exe。无需 Python；如果 Windows 报告运行库缺失，可使用 Microsoft 官方 x64 VC++ Redistributable。行情取自公开端点，受交易所地区可用性及网络影响。支持适用的 Windows HTTP 代理与显式绕过规则。

股票及 ETF 映射合约是交易所衍生品。浮窗提供迷你 K 线和本地价格提醒，无交易账户或下单功能，与交易所无官方合作。断线时关注 REST 和过期状态，通知可能延迟。已验收 EXE 的窗口可能显示内嵌 0.2.0-dev 标签。

项目使用 MIT 许可。第三方许可、对应源码、构建和 LGPL 库替换说明随同版本 Compliance-and-Sources 附件提供，并用 SHA256SUMS.txt 核验。问题反馈：https://github.com/haonan-builds/market-float-widget/issues
