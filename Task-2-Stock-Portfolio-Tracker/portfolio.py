"""Core logic for the CodeAlpha Stock Portfolio Tracker (Task 2).

The Portfolio class is deliberately separate from the CLI so it can be
unit-tested without any user input. Prices come from a small built-in
table by default (so the tool works offline); an optional live provider
fetches end-of-day prices from Stooq's free CSV endpoint and falls back
to the built-in table whenever the network is unavailable.
"""

from __future__ import annotations

import csv
import io
import json
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path

# Built-in reference prices (USD). Used offline and as a fallback.
BUILTIN_PRICES: dict[str, float] = {
    "AAPL": 232.50,
    "MSFT": 428.10,
    "GOOGL": 171.90,
    "AMZN": 201.40,
    "NVDA": 138.25,
    "TSLA": 248.90,
    "META": 563.20,
    "NFLX": 762.00,
}


class PriceProvider:
    """Returns the current price for a ticker.

    Order of lookup: live Stooq quote (only when ``live=True`` and the
    fetch succeeds), then the built-in table, then any manually set
    override. Unknown tickers raise KeyError with a clear message.
    """

    def __init__(self, live: bool = False) -> None:
        self.live = live
        self.overrides: dict[str, float] = {}

    def set_price(self, ticker: str, price: float) -> None:
        if price <= 0:
            raise ValueError("price must be positive")
        self.overrides[ticker.upper()] = float(price)

    def get_price(self, ticker: str) -> float:
        symbol = ticker.upper()
        if symbol in self.overrides:
            return self.overrides[symbol]
        if self.live:
            live_price = self._fetch_stooq(symbol)
            if live_price is not None:
                return live_price
        if symbol in BUILTIN_PRICES:
            return BUILTIN_PRICES[symbol]
        raise KeyError(
            f"No price for '{symbol}'. Set one with set_price() or add it "
            "to BUILTIN_PRICES."
        )

    @staticmethod
    def _fetch_stooq(symbol: str) -> float | None:
        """Fetch the latest close from Stooq (free, no API key)."""
        url = f"https://stooq.com/q/l/?s={symbol.lower()}.us&f=sd2t2ohlcv&h&e=csv"
        try:
            with urllib.request.urlopen(url, timeout=8) as response:
                text = response.read().decode("utf-8", errors="replace")
            rows = list(csv.DictReader(io.StringIO(text)))
            if rows and rows[0].get("Close") not in (None, "", "N/D"):
                return float(rows[0]["Close"])
        except Exception:
            return None  # offline or bad symbol: caller falls back
        return None


@dataclass
class Holding:
    ticker: str
    quantity: float
    buy_price: float

    def __post_init__(self) -> None:
        self.ticker = self.ticker.upper()
        if self.quantity <= 0:
            raise ValueError("quantity must be positive")
        if self.buy_price <= 0:
            raise ValueError("buy_price must be positive")

    @property
    def invested(self) -> float:
        return self.quantity * self.buy_price


@dataclass
class Portfolio:
    """A collection of holdings with valuation and reporting."""

    provider: PriceProvider = field(default_factory=PriceProvider)
    holdings: dict[str, Holding] = field(default_factory=dict)

    def add(self, ticker: str, quantity: float, buy_price: float) -> Holding:
        """Add shares; repeat buys merge at a weighted average price."""
        symbol = ticker.upper()
        if symbol in self.holdings:
            old = self.holdings[symbol]
            total_qty = old.quantity + quantity
            avg = (old.invested + quantity * buy_price) / total_qty
            self.holdings[symbol] = Holding(symbol, total_qty, avg)
        else:
            self.holdings[symbol] = Holding(symbol, quantity, buy_price)
        return self.holdings[symbol]

    def remove(self, ticker: str, quantity: float | None = None) -> None:
        """Remove all shares of a ticker, or only ``quantity`` shares."""
        symbol = ticker.upper()
        if symbol not in self.holdings:
            raise KeyError(f"'{symbol}' is not in the portfolio")
        if quantity is None or quantity >= self.holdings[symbol].quantity:
            del self.holdings[symbol]
        else:
            if quantity <= 0:
                raise ValueError("quantity must be positive")
            self.holdings[symbol].quantity -= quantity

    def current_value(self, ticker: str) -> float:
        holding = self.holdings[ticker.upper()]
        return holding.quantity * self.provider.get_price(holding.ticker)

    def profit_loss(self, ticker: str) -> float:
        holding = self.holdings[ticker.upper()]
        return self.current_value(ticker) - holding.invested

    def totals(self) -> dict[str, float]:
        invested = sum(h.invested for h in self.holdings.values())
        value = sum(self.current_value(t) for t in self.holdings)
        pnl = value - invested
        return {
            "invested": round(invested, 2),
            "current_value": round(value, 2),
            "profit_loss": round(pnl, 2),
            "profit_loss_pct": round((pnl / invested * 100) if invested else 0.0, 2),
        }

    def report_rows(self) -> list[dict[str, object]]:
        total_value = self.totals()["current_value"] or 1.0
        rows: list[dict[str, object]] = []
        for ticker in sorted(self.holdings):
            h = self.holdings[ticker]
            price = self.provider.get_price(ticker)
            value = h.quantity * price
            rows.append(
                {
                    "ticker": ticker,
                    "quantity": h.quantity,
                    "buy_price": round(h.buy_price, 2),
                    "current_price": round(price, 2),
                    "invested": round(h.invested, 2),
                    "current_value": round(value, 2),
                    "profit_loss": round(value - h.invested, 2),
                    "allocation_pct": round(value / total_value * 100, 2),
                }
            )
        return rows

    def export_csv(self, path: str | Path) -> Path:
        target = Path(path)
        rows = self.report_rows()
        with target.open("w", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(
                fh,
                fieldnames=[
                    "ticker", "quantity", "buy_price", "current_price",
                    "invested", "current_value", "profit_loss",
                    "allocation_pct",
                ],
            )
            writer.writeheader()
            writer.writerows(rows)
        return target

    def export_txt(self, path: str | Path) -> Path:
        target = Path(path)
        lines = ["Stock Portfolio Summary", "=" * 60]
        for row in self.report_rows():
            lines.append(
                f"{row['ticker']:<6} qty {row['quantity']:<8} "
                f"buy ${row['buy_price']:<9} now ${row['current_price']:<9} "
                f"value ${row['current_value']:<11} "
                f"P/L ${row['profit_loss']:<10} ({row['allocation_pct']}%)"
            )
        t = self.totals()
        lines.append("-" * 60)
        lines.append(
            f"Invested ${t['invested']} | Current ${t['current_value']} | "
            f"P/L ${t['profit_loss']} ({t['profit_loss_pct']}%)"
        )
        target.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return target

    def save(self, path: str | Path) -> Path:
        target = Path(path)
        data = {
            t: {"quantity": h.quantity, "buy_price": h.buy_price}
            for t, h in self.holdings.items()
        }
        target.write_text(json.dumps(data, indent=2), encoding="utf-8")
        return target

    @classmethod
    def load(cls, path: str | Path, provider: PriceProvider | None = None) -> "Portfolio":
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        portfolio = cls(provider=provider or PriceProvider())
        for ticker, values in data.items():
            portfolio.add(ticker, float(values["quantity"]), float(values["buy_price"]))
        return portfolio
