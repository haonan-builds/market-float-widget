# Market Float Widget v0.2.0-beta.1

A Windows x64 desktop widget for public market quotes, mini candlesticks and price notifications.

| Exchange | Markets |
|---|---|
| Binance | Spot, supported USDT perpetuals and TradFi perpetuals |
| Bitget | Spot, supported USDT perpetuals including RWA |
| OKX | Spot and USDT SWAP |

Extract the entire portable ZIP and open Market-Float-Widget.exe beside _internal. No Python installation is needed. The application uses public market endpoints. Connectivity is subject to exchange availability and local network rules; supported Windows HTTP proxy settings and explicit bypass rules are respected. Use the official Microsoft x64 VC++ Redistributable if Windows reports a missing runtime.

Quotes show exchange prices. Stock/ETF-linked perpetuals are derivatives. The widget has no account or order execution capability and no exchange affiliation. Alerts are local notifications and can be delayed by outages. REST polling and stale quotes remain labeled separately. The accepted EXE may display its embedded 0.2.0-dev label.

The application is MIT licensed. Third-party terms, LGPL library replacement instructions and corresponding source/build inputs are furnished in the companion Compliance-and-Sources ZIP with the same release. See SHA256SUMS.txt. Report reproducible issues at https://github.com/haonan-builds/market-float-widget/issues.
