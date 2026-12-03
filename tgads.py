#!/usr/bin/env python3
"""tgads — калькулятор рекламной кампании в Telegram.

Команды:
  cpm         цена 1000 показов и цена просмотра
  cpl         цена подписчика/заявки
  plan        медиаплан по CSV каналов: CPM, прогноз подписчиков, маржа
  breakeven   сколько клиентов нужно, чтобы покрыть расходы

CSV каналов: channel,subscribers,reach,price
"""
from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path


def money(x: float) -> str:
    return f"{x:,.0f}".replace(",", " ") + " ₽"


def cmd_cpm(a) -> int:
    if a.impressions <= 0:
        print("error: impressions must be > 0", file=sys.stderr)
        return 2
    cpm = a.price / a.impressions * 1000
    cpv = a.price / a.impressions
    print(f"CPM: {money(cpm)}  ·  цена просмотра: {cpv:.3f} ₽")
    return 0


def cmd_cpl(a) -> int:
    if a.results <= 0:
        print("error: results must be > 0", file=sys.stderr)
        return 2
    print(f"CPL: {money(a.spend / a.results)}  (расход {money(a.spend)} / {a.results})")
    return 0


def read_channels(path: Path) -> list[dict]:
    rows = []
    with path.open(newline="", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)
        need = {"channel", "subscribers", "reach", "price"}
        missing = need - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"CSV: нет колонок {', '.join(sorted(missing))}")
        for r in reader:
            if not r.get("channel"):
                continue
            rows.append({
                "channel": r["channel"].strip(),
                "subscribers": int(float(r["subscribers"] or 0)),
                "reach": int(float(r["reach"] or 0)),
                "price": float(r["price"] or 0),
            })
    return rows


def cmd_plan(a) -> int:
    try:
        rows = read_channels(a.channels)
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if not rows:
        print("error: пустой список каналов", file=sys.stderr)
        return 2

    print(f"{'Канал':22} {'Охват':>8} {'Цена':>10} {'CPM':>9} {'Подписчики':>11}")
    total_cost = total_subs = 0.0
    for r in rows:
        cpm = r["price"] / r["reach"] * 1000 if r["reach"] else 0
        subs = r["price"] / a.cpl * a.conversion if a.cpl else 0
        total_cost += r["price"]
        total_subs += subs
        print(f"{r['channel'][:22]:22} {r['reach']:>8} {money(r['price']):>10} "
              f"{money(cpm):>9} {subs:>11.0f}")

    print("-" * 64)
    print(f"Итого закупка: {money(total_cost)}  ·  прогноз подписчиков: {total_subs:.0f}")
    if total_subs:
        print(f"Фактический CPL: {money(total_cost / total_subs)}")
    revenue = total_subs * a.sell_cpl + a.fee
    margin = revenue - total_cost
    pct = margin / revenue * 100 if revenue else 0
    print(f"Выручка (по {money(a.sell_cpl)}/подписчик + фикс {money(a.fee)}): {money(revenue)}")
    print(f"Маржа: {money(margin)} ({pct:.1f}%)")
    if margin < 0:
        print("ВНИМАНИЕ: план убыточен", file=sys.stderr)
        return 1
    return 0


def cmd_breakeven(a) -> int:
    per_client = a.fee + a.margin_per_client
    if per_client <= 0:
        print("error: маржа с клиента должна быть > 0", file=sys.stderr)
        return 2
    n = a.costs / per_client
    print(f"Безубыточность: {n:.1f} клиента (расходы {money(a.costs)} / "
          f"маржа {money(per_client)})")
    print(f"Минимум клиентов: {int(n) + (1 if n % 1 else 0)}")
    return 0


def build() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(prog="tgads", description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)

    c = sub.add_parser("cpm", help="CPM по цене и показам")
    c.add_argument("--price", type=float, required=True)
    c.add_argument("--impressions", type=float, required=True)
    c.set_defaults(fn=cmd_cpm)

    l = sub.add_parser("cpl", help="цена подписчика")
    l.add_argument("--spend", type=float, required=True)
    l.add_argument("--results", type=float, required=True)
    l.set_defaults(fn=cmd_cpl)

    p = sub.add_parser("plan", help="медиаплан по CSV каналов")
    p.add_argument("channels", type=Path)
    p.add_argument("--cpl", type=float, default=250, help="закупочная цена подписчика")
    p.add_argument("--conversion", type=float, default=1.0, help="доля дошедших до подписки")
    p.add_argument("--sell-cpl", type=float, default=400, help="цена для клиента")
    p.add_argument("--fee", type=float, default=15000, help="фикс за ведение")
    p.set_defaults(fn=cmd_plan)

    b = sub.add_parser("breakeven", help="точка безубыточности")
    b.add_argument("--costs", type=float, required=True, help="постоянные расходы в месяц")
    b.add_argument("--fee", type=float, default=15000)
    b.add_argument("--margin-per-client", type=float, default=13250)
    b.set_defaults(fn=cmd_breakeven)
    return ap


def main(argv: list[str] | None = None) -> int:
    args = build().parse_args(argv)
    try:
        return args.fn(args)
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
