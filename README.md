# tgads

[![ci](https://github.com/Anne117/tgads-calc/actions/workflows/ci.yml/badge.svg)](https://github.com/Anne117/tgads-calc/actions/workflows/ci.yml)
[![license](https://img.shields.io/badge/license-MIT-green)](LICENSE)

CLI calculator for Telegram ad campaigns: CPM, CPL, media plan and break-even.

```bash
python3 tgads.py cpm --price 3675 --impressions 5250
python3 tgads.py cpl --spend 30000 --results 120
python3 tgads.py plan examples/channels.csv --cpl 250 --sell-cpl 400 --fee 15000
python3 tgads.py breakeven --costs 20000
```

## Commands

| Command | What it computes |
|---|---|
| `cpm` | cost per 1000 impressions and cost per view |
| `cpl` | cost per subscriber or lead |
| `plan` | channel CSV → CPM, expected subscribers, revenue, margin |
| `breakeven` | how many clients cover fixed costs |

Channel CSV: `channel,subscribers,reach,price`.

## Example

```
Channel                   Reach      Price       CPM   Subscribers
@ai_news                   5250    3 675 ₽     700 ₽            15
...
Total spend: 11 305 ₽  ·  expected subscribers: 45
Margin: 21 783 ₽ (65.8%)
```

## Formulas

- CPM = price / impressions × 1000
- subscribers = price / CPL × conversion
- margin = subscribers × client price + fee − spend
- break-even = costs / (fee + margin per client)

## Tests

```bash
python -m pytest tests -q
```

## Limitations

- Linear forecast: no audience fatigue, no channel overlap.
- One channel = one post; package discounts are not modelled.
- Does not replace actual CPL measurements after a test.

## Кратко по-русски

Калькулятор рекламы в Telegram: CPM, цена подписчика, медиаплан по списку каналов и точка
безубыточности. Считает прогноз подписчиков, выручку и маржу до запуска кампании.

## License

MIT © 2026 Anne (Anne117)
