# 📈 Task 2 — Stock Portfolio Tracker

> Track your investments from the terminal: add holdings, see live values and
> profit/loss, and export clean reports to CSV or TXT.

[← Back to all tasks](../README.md) · [Task 1](../Task-1-Hangman-Game/) · [Task 3](../Task-3-Task-Automation/) · [Task 4](../Task-4-Basic-Chatbot/)

## 🎯 Objective

Build a stock portfolio tracker: the user enters stock names and quantities,
the program looks up prices from a built-in price dictionary (e.g. AAPL,
TSLA), calculates the total investment value, and can save the result to a
`.txt` or `.csv` file.

## 🧠 Concepts used

| Concept | Where it appears |
|---------|------------------|
| Dictionary | The built-in price table (`BUILTIN_PRICES`) and holdings storage |
| Input / output | Interactive CLI with validated numeric input |
| Arithmetic | Weighted-average buy price, current value, profit/loss, allocation % |
| File handling | CSV/TXT report export, JSON save/load of the portfolio |
| Classes | `Portfolio`, `Holding` and `PriceProvider` separate logic from I/O |

## ⚙️ How it works

```mermaid
flowchart TD
    A[Start] --> B{--demo?}
    B -- Yes --> C[Load sample holdings]
    B -- No --> D[Interactive menu]
    D --> E[Add / remove holding<br/>ticker, quantity, buy price]
    E --> F{Valid input?}
    F -- No --> G[Friendly error, ask again]
    G --> D
    F -- Yes --> H[Portfolio updates<br/>weighted-average buy price]
    C --> I[Show report table]
    H --> I
    I --> J[Per-stock value, P/L,<br/>allocation, totals]
    J --> K[Export CSV / TXT report<br/>save portfolio.json]
    K --> D
```

Prices come from a built-in reference table so the tracker works **fully
offline**. An optional `--live` mode fetches end-of-day prices from Stooq's
free CSV endpoint and silently falls back to the built-in table if the
network is unavailable. Buying more of a stock you already own merges the
holding at a weighted-average buy price, exactly like a real brokerage.

## 🖥️ Demo

Real output of `python stock_tracker.py --demo`:

```text
Demo portfolio (built-in prices, works offline):

Ticker  Qty     Buy $     Now $     Value $     P/L $      Alloc %
------------------------------------------------------------------------
AAPL    15      215.0     232.5     3487.5      262.5      38.39
MSFT    5       400.0     428.1     2140.5      140.5      23.56
NVDA    25      110.5     138.25    3456.25     693.75     38.05
------------------------------------------------------------------------
Invested $7987.5 | Current $9084.25 | P/L $1096.75 (13.73%)

Wrote portfolio_report.csv, portfolio_report.txt and portfolio.json
```

## ▶️ How to run

```bash
python stock_tracker.py            # interactive tracker (offline prices)
python stock_tracker.py --live     # fetch live prices from Stooq
python stock_tracker.py --demo     # sample portfolio + reports, no input
```

Standard library only — `requirements.txt` is included for completeness and
lists no third-party packages.

## 🧪 How to test

```bash
python -m unittest discover -s tests -v
```

8 tests cover adding/merging holdings, valuation, profit/loss, totals,
CSV/TXT export, JSON save/load round-trips, and error handling for unknown
tickers and invalid quantities.

## 🚀 Possible extensions

- Historical price charts (ASCII sparkline or `matplotlib` export)
- Price alerts when a holding crosses a target
- Multi-currency support and dividend tracking
- Import holdings from a broker CSV export

---

[← Back to all tasks](../README.md)
