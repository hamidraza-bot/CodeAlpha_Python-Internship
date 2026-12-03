"""Command-line interface for the Stock Portfolio Tracker.

Usage:
    python stock_tracker.py            # interactive menu
    python stock_tracker.py --demo     # non-interactive demo run
    python stock_tracker.py --live     # interactive, with live Stooq prices
"""

from __future__ import annotations

import argparse
import sys

from portfolio import BUILTIN_PRICES, Portfolio, PriceProvider

DATA_FILE = "portfolio.json"


def show(portfolio: Portfolio) -> None:
    if not portfolio.holdings:
        print("Portfolio is empty. Add a stock first.")
        return
    print(f"\n{'Ticker':<8}{'Qty':<8}{'Buy $':<10}{'Now $':<10}{'Value $':<12}{'P/L $':<11}{'Alloc %'}")
    print("-" * 72)
    for row in portfolio.report_rows():
        print(
            f"{row['ticker']:<8}{row['quantity']:<8}{row['buy_price']:<10}"
            f"{row['current_price']:<10}{row['current_value']:<12}"
            f"{row['profit_loss']:<11}{row['allocation_pct']}"
        )
    t = portfolio.totals()
    print("-" * 72)
    print(
        f"Invested ${t['invested']} | Current ${t['current_value']} | "
        f"P/L ${t['profit_loss']} ({t['profit_loss_pct']}%)\n"
    )


def demo() -> None:
    portfolio = Portfolio()
    portfolio.add("AAPL", 10, 210.00)
    portfolio.add("NVDA", 25, 110.50)
    portfolio.add("MSFT", 5, 400.00)
    portfolio.add("AAPL", 5, 225.00)  # merges at weighted average
    print("Demo portfolio (built-in prices, works offline):")
    show(portfolio)
    portfolio.export_csv("portfolio_report.csv")
    portfolio.export_txt("portfolio_report.txt")
    portfolio.save(DATA_FILE)
    print("Wrote portfolio_report.csv, portfolio_report.txt and portfolio.json")


def ask_float(prompt: str) -> float:
    while True:
        try:
            return float(input(prompt).strip())
        except ValueError:
            print("Please enter a number, e.g. 10 or 232.50")


def interactive(live: bool) -> None:
    portfolio = Portfolio(provider=PriceProvider(live=live))
    print("Stock Portfolio Tracker — CodeAlpha Task 2")
    print("Known tickers:", ", ".join(sorted(BUILTIN_PRICES)))
    while True:
        print("\n1) Add stock  2) Remove stock  3) View portfolio")
        print("4) Set price  5) Export CSV/TXT  6) Save  7) Load  8) Exit")
        choice = input("Choose: ").strip()
        try:
            if choice == "1":
                ticker = input("Ticker (e.g. AAPL): ").strip().upper()
                qty = ask_float("Quantity: ")
                price = ask_float("Buy price per share ($): ")
                portfolio.add(ticker, qty, price)
                print(f"Added {qty} x {ticker}.")
            elif choice == "2":
                ticker = input("Ticker to remove: ").strip().upper()
                raw = input("Quantity (blank = all): ").strip()
                portfolio.remove(ticker, float(raw) if raw else None)
                print(f"Removed {ticker}.")
            elif choice == "3":
                show(portfolio)
            elif choice == "4":
                ticker = input("Ticker: ").strip().upper()
                portfolio.provider.set_price(ticker, ask_float("Current price ($): "))
                print(f"Price set for {ticker}.")
            elif choice == "5":
                print("CSV:", portfolio.export_csv("portfolio_report.csv"))
                print("TXT:", portfolio.export_txt("portfolio_report.txt"))
            elif choice == "6":
                print("Saved:", portfolio.save(DATA_FILE))
            elif choice == "7":
                portfolio = Portfolio.load(DATA_FILE, provider=portfolio.provider)
                print("Loaded portfolio.json")
            elif choice == "8":
                print("Goodbye.")
                return
            else:
                print("Enter a number from 1 to 8.")
        except (KeyError, ValueError) as exc:
            print("Error:", exc)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Stock Portfolio Tracker")
    parser.add_argument("--demo", action="store_true", help="run a non-interactive demo")
    parser.add_argument("--live", action="store_true", help="fetch live prices from Stooq")
    args = parser.parse_args(argv)
    if args.demo:
        demo()
    else:
        interactive(live=args.live)
    return 0


if __name__ == "__main__":
    sys.exit(main())
