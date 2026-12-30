"""Zero-dependency net profit and reverse-pricing helper using 2026 US baseline rates."""

from __future__ import annotations

import json
from pathlib import Path


def load_platforms(path: str | Path = "fees-2026.json") -> list[dict]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return [p for p in data["platforms"] if p.get("pct_fee") is not None]


def calc_fee(price: float, pct_fee: float, fixed_fee: float = 0.0, min_fee: float = 0.0, shipping_charged: float = 0.0, tax_rate: float = 0.0) -> float:
    fee_base = (price + shipping_charged) * (1.0 + tax_rate)
    return max(min_fee, fee_base * pct_fee + fixed_fee)


def calc_net_profit(price: float, cogs: float, pct_fee: float, fixed_fee: float = 0.0, min_fee: float = 0.0, shipping_charged: float = 0.0, shipping_label: float = 0.0, tax_rate: float = 0.0) -> float:
    fee = calc_fee(price, pct_fee, fixed_fee, min_fee, shipping_charged, tax_rate)
    return (price + shipping_charged) - fee - cogs - shipping_label


def reverse_listing_price(target_profit: float, cogs: float, pct_fee: float, fixed_fee: float = 0.0, min_fee: float = 0.0, shipping_charged: float = 0.0, shipping_label: float = 0.0, tax_rate: float = 0.0) -> float:
    denom = 1.0 - pct_fee * (1.0 + tax_rate)
    if denom <= 0:
        raise ValueError("Effective fee rate must be below 100%.")
    candidate = (target_profit + cogs + shipping_label + fixed_fee) / denom - shipping_charged
    if min_fee > 0 and calc_fee(candidate, pct_fee, fixed_fee, 0.0, shipping_charged, tax_rate) < min_fee:
        candidate = target_profit + cogs + shipping_label + min_fee - shipping_charged
    return round(candidate, 2)


if __name__ == "__main__":
    sample_price, sample_cogs, target_net = 60.0, 18.0, 30.0
    print(f"Example: $${sample_price:.2f} sale | $${sample_cogs:.2f} COGS | 7% buyer tax (excl. fixed shipping)")
    print(f"${'Platform':<22} {'Net Profit':>10} {'Price for $30 Net':>18}")
    print("-" * 52)
    for p in load_platforms(Path(__file__).with_name("fees-2026.json"))[:8]:
        net = calc_net_profit(sample_price, sample_cogs, p["pct_fee"], p["fixed_fee"], p["min_fee"], tax_rate=0.07)
        rev = reverse_listing_price(target_net, sample_cogs, p["pct_fee"], p["fixed_fee"], p["min_fee"], tax_rate=0.07)
        print(f"{p['name']:<22} $${net:>9.2f} $${rev:>17.2f}")
