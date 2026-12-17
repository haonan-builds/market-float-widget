[English](README.md) · [简体中文](README_CN.md)

# Market Float Widget

**Live market prices in a small desktop window.**

Keep a watchlist visible while you work. Open a mini chart or set a local price alert right from the widget.

Windows x64 · Open source · Binance, Bitget, OKX

**[↓ Download for Windows](https://github.com/haonan-builds/market-float-widget/releases)** · [View Releases](https://github.com/haonan-builds/market-float-widget/releases)

![Market Float Widget watchlist in dark mode](docs/screenshots/main-dark.png)

## Download and quick start

1. Open [Releases](https://github.com/haonan-builds/market-float-widget/releases) and download the Windows x64 ZIP from a published release.
2. Extract the entire ZIP. Run `Market-Float-Widget.exe` beside the `_internal` folder. The portable package includes its Python runtime.
3. Add a symbol by choosing its exchange and market. Double-click a watchlist row to open its chart. Right-click a row to set a price alert.

Use the tray menu to restore or exit the widget. Your watchlist and settings are saved locally.

## Product preview

![Watchlist in light mode](docs/screenshots/main-light.png)

![Candlestick popup in dark mode](docs/screenshots/kline-dark.png)

## Features

- Live quotes in a compact, always-on-top watchlist, with light and dark themes.
- Mini candlestick charts with selectable intervals.
- Local price alerts tied to the selected instrument and market.
- REST quote fallback and stale-data indicators when live updates are interrupted.

## Supported exchanges and markets

| Exchange | Markets |
| --- | --- |
| Binance | Spot, supported USDT perpetuals and TradFi perpetuals |
| Bitget | Spot, supported USDT perpetuals including RWA contracts |
| OKX | Spot and USDT SWAP |

## Known limitations

- Windows x64 Beta. Availability depends on exchange endpoints and your network.
- With some Windows static proxy configurations, opening a chart or switching intervals can take several seconds while Windows resolves hostnames for bypass rules.
- Stock- or ETF-linked perpetuals show exchange derivative prices. This independent widget provides market monitoring and local alerts without trading execution.

## Feedback

[Open an issue](https://github.com/haonan-builds/market-float-widget/issues) with your version, exchange, market, instrument ID and steps to reproduce. Attach a redacted screenshot or log if available.

## Open source and licenses

The application source is available under the [MIT License](LICENSE). See the [build guide](BUILD.md), [distribution notes](DISTRIBUTION.md), [third-party notices](THIRD_PARTY_NOTICES.md) and [corresponding source guide](CORRESPONDING_SOURCE.md) for Qt, PySide6 and other dependencies. Use the matching compliance and source attachment on the release page.
