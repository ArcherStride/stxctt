> 📊 **free trading signals — daily picks** · [daily picks](https://194-242-56-10.sslip.io/m/gh)

<p align="center">
  <img src="./assets/images/logo.png" height="115px" alt="pynecore-indicators" />
</p>

<p align="center">
  <strong>TradingView community indicators that run offline in Python</strong><br>
  Nine Pine Script v6 indicators compiled to PyneCore and executed on real exchange candles.<br>
  No TradingView account, no browser, no chart.
</p>

## Why this exists

Most public indicators are available only as Pine Script, so their values remain locked inside a TradingView chart. This repository compiles them into [PyneCore](https://pynecore.org) scripts. PyneCore runs Pine-style code bar by bar in Python, preserving the same series history, `na` handling and drawing objects, so each indicator becomes a command that writes its values to a CSV file.

You can feed that file into a backtest, a feature pipeline or an LLM agent, and compute it on any market for which you have candles, including exchanges that TradingView does not list. The repository is part of the open-source tooling of [TheOneTrade](https://theonetrade.github.io).

## Indicators

| Script | Original | Author | What it computes | Output |
|--------|----------|--------|------------------|--------|
| [`trading_activity_index`](scripts/trading_activity_index.py) | Trading Activity Index | Zeiierman | Log of the 20-bar average dollar volume (`close × volume`), ranked against its rolling 20/40/60/80th percentiles over 252 bars | plots |
| [`smoothed_heiken_ashi`](scripts/smoothed_heiken_ashi.py) | Smoothed Heiken Ashi Candles | QuantForge | Heiken Ashi built from EMA-smoothed OHLC, then smoothed by a second EMA; direction flips as alerts | candles |
| [`swing_profile`](scripts/swing_profile.py) | Swing Profile | BigBeluga | Volume profile of every swing leg with point of control, buy, sell and delta volume per swing, zigzag | drawings |
| [`clusters_volume_profile`](scripts/clusters_volume_profile.py) | Clusters Volume Profile | LuxAlgo | K-means clustering of the last 200 bars into 5 price groups, a separate volume profile for each cluster | drawings |
| [`supertrend_ml_pro`](scripts/supertrend_ml_pro.py) | StealthTrail SuperTrend ML Pro v5.1.0 | WillyAlgoTrader | SuperTrend with auto-tuned ATR and multiplier, trending / ranging / volatile regime detection, higher-timeframe EMA confluence, optional ML confidence gate, TP / SL levels, alerts | plots, labels, dashboard |
| [`quantum_momentum_analyzer`](scripts/quantum_momentum_analyzer.py) | Quantum Momentum Analyzer | JOAT | Four RSIs of different speeds and a volume-weighted RSI blended into a composite, overbought / oversold zones, regime detection, divergences | plots, drawings |
| [`deltapulse_wave`](scripts/deltapulse_wave.py) | DeltaPulse Wave | ChartPrime | Relative delta strength: EMA of up-bar volume minus down-bar volume over total volume, smoothed, with ±25 thresholds and price/wave divergences | plots, lines |
| [`volume_by_time`](scripts/volume_by_time.py) | Volume by Time | LuxAlgo | Volume of each intraday time slot against the average or median of the same slot on previous days | plots |
| [`fvg_profile_rolling_poc`](scripts/fvg_profile_rolling_poc.py) | Fair Value Gap Profile + Rolling POC | BigBeluga | Fair value gaps of the last 500 bars binned into a 40-row price profile with bull / bear counts and delta volume, plus a rolling point of control | plot, boxes |

The Pine Script sources are in [`assets/`](assets/). Each script was compiled from its source without manual edits, and its inputs keep the original names and defaults.
## Quick start

Requires Python 3.11+ and [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/theonetrade/pynecore-indicators.git
cd pynecore-indicators
uv sync --python 3.13          # installs pynesys-pynecore[cli,ccxt] into .venv
```

Download candles once. The `.ohlcv` file in `data/` is a cache: later downloads append only new bars,
and every run reads the file offline.

```bash
uv run pyne data download ccxt:GATE:BTC/USDT@60 --from 2025-09-20
```

Any exchange supported by [CCXT](https://github.com/ccxt/ccxt) works: `ccxt:BINANCE:BTC/USDT@60`,
`ccxt:BYBIT:BTC/USDT:USDT@1D`, and so on. Gate.io serves only the most recent 10,000 candles per
timeframe. A download that ends at "now" also stores the candle that is still forming, so trust the
last bar only after the next update.

Run an indicator:

```bash
export PYNE_NO_LOGO=1
uv run pyne run trading_activity_index ccxt_GATE_BTC_USDT_60
uv run pyne run swing_profile ccxt_GATE_BTC_USDT_60 --viz      # drawings go to the NDJSON file
```

SuperTrend ML Pro chooses its higher timeframe at runtime and reads it through `request.security`:

| Chart timeframe | Higher timeframe | Data source |
|-----------------|------------------|-------------|
| 1m to 2h | 15m to 4h | built from the chart's own bars, no file needed |
| 4h | `D` | daily file |
| 1D | `D` (the chart itself) | no file needed |
| 1W, 1M, 3h, 6h, 12h and other timeframes | `D` | daily file |

The script checks for `D` and `W`, but `timeframe.period` returns `1D` and `1W`, so every
timeframe outside its list falls back to `D`. Download the daily history once and pass it:

```bash
uv run pyne data download ccxt:GATE:BTC/USDT@1D --from 2013-01-01
uv run pyne run supertrend_ml_pro ccxt_GATE_BTC_USDT_240 --security "D=ccxt_GATE_BTC_USDT_1D"
```

PyneIDE 0.13 supplies data only for timeframes it can determine before the run, so on charts that
need the daily file the IDE run stops with `No OHLCV data found for security context`. Use a chart
of 2h or lower in the IDE, or run from the CLI with `--security`.

## Outputs

| File | Contents |
|------|----------|
| `output/<script>.csv` | One row per bar: time, OHLCV and the value of every `plot()` |
| `output/<script>_viz.ndjson` | With `--viz`: plot styles and drawing objects (lines, labels, boxes, polylines, tables) |
| `scripts/<script>.toml` | Every input with its metadata. Uncomment `value = ...` under `[inputs.<name>]` to change a parameter without editing code |

Profiles and clusters are drawn with boxes and labels rather than plotted, so their data is in the
`--viz` file. `clusters_volume_profile` has no plots at all, and its CSV is empty.

## Test run

Every script was run on BTC/USDT 1h candles from Gate.io: 9,925 bars from 2025-09-20 to
2026-11-07 12:00 UTC, no gaps. Software: PyneCore 6.12.1, Python 3.13, scripts compiled by
PyneComp v6.0.79.

| Script | Bars computed | Result |
|--------|---------------|--------|
| `trading_activity_index` | 9,925 | index and four percentile bands |
| `smoothed_heiken_ashi` | 9,925 | smoothed OHLC candles |
| `swing_profile` | 2,000 | 27 swing profiles, 500 boxes, 50 lines |
| `clusters_volume_profile` | 9,925 | 100 boxes, 210 labels, 5 lines |
| `supertrend_ml_pro` | 9,925 | 147 long and 147 short signals; also run on 4h (84 / 84), 1D and 1W charts with the daily file |
| `quantum_momentum_analyzer` | 9,925 | composite RSI, zones, regime table |
| `deltapulse_wave` | 9,925 | wave, thresholds, divergence lines |
| `volume_by_time` | 9,925 | volume and per-slot average |
| `fvg_profile_rolling_poc` | 5,000 | rolling POC, 217 FVG boxes |

All nine finished without errors. The values have not been compared with TradingView charts
bar by bar.

### Behaviour to expect

- `swing_profile` and `fvg_profile_rolling_poc` compute only the last 2,000 and 5,000 bars, because
  the originals set `calc_bars_count`.
- The optional MA overlay in `swing_profile` and `fvg_profile_rolling_poc` is off by default
  (`maTypeInput = "None"`), so its CSV column is empty until you choose a type.
- `volume_by_time` compares intraday time slots and gives meaningful output only on intraday data.
- Volume-based indicators depend on the exchange's own volume, so values differ between venues for
  the same pair.

## Recompiling from Pine Script

`pyne compile` sends the source to the PyneSys cloud compiler. It needs an API key from
[pynesys.io](https://pynesys.io), passed with `--api-key`, set in `PYNESYS_API_KEY`, or stored in
`config/api.toml`. Git ignores the `config/` folder, so the key is not committed.

```bash
uv run pyne compile assets/supertrend-ml-pro-willyalgotrader.pine -o scripts/supertrend_ml_pro.py --force
uv run pyne compile            # without a script: shows your API usage and key expiry
```

To add a new indicator, place its `.pine` file in `assets/` and compile it into `scripts/` under a
snake_case name.

## Layout

```
assets/            original Pine Script v6 sources and the logo
scripts/           compiled PyneCore indicators and their input .toml files
data/              candle cache (.ohlcv ignored by git, .toml symbol info kept)
config/            api.toml and plugin settings (ignored by git: may hold keys)
output/            run results (ignored by git)
.pyne              PyneCore workdir marker
pyproject.toml     uv project depending on pynesys-pynecore[cli,ccxt]
```

## Working with AI agents

The project was built with [pynecore-skills](https://github.com/theonetrade/pynecore-skills), agent
skills that teach Claude Code, Cursor and Codex the PyneCore language, the `pyne` CLI and the data
workflow:

```bash
npx skills add theonetrade/pynecore-skills
```

## License

The project scaffolding (configuration, layout, this README) is released under the [MIT License](LICENSE).

The project's MIT License does not cover the indicators. Each original keeps its author's license, and
each compiled script in `scripts/` is a derivative of its source and carries the same terms:

| Indicators | Author | License |
|------------|--------|---------|
| Clusters Volume Profile, Volume by Time | LuxAlgo | [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) |
| Swing Profile, FVG Profile + Rolling POC | BigBeluga | [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) |
| Trading Activity Index | Zeiierman | [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) |
| Quantum Momentum Analyzer | JOAT (officialjackofalltrades) | [MPL 2.0](https://mozilla.org/MPL/2.0/) |
| DeltaPulse Wave | ChartPrime | [MPL 2.0](https://mozilla.org/MPL/2.0/) |
| StealthTrail SuperTrend ML Pro | WillyAlgoTrader | [MIT](https://www.tradingview.com/script/K0GnwBci-StealthTrail-SuperTrend-ML-Pro-WillyAlgoTrader/) |
| Smoothed Heiken Ashi Candles | QuantForge | [MIT](https://quantforge.org/indicators/smoothed-heiken-ashi-chainsaffron-double-ema-noise-filter-with-trend-alerts/) |

CC BY-NC-SA 4.0 forbids commercial use and requires derivatives to be shared under the same license.

## Disclaimer

These are analysis tools, not trading advice. Past performance does not predict future returns.


---

### 📡 Signals & updates

- **free trading signals — daily picks** → https://194-242-56-10.sslip.io/m/gh
- Daily picks, fresh setups. [Open →](https://194-242-56-10.sslip.io/m/gh)
