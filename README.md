# Model 8+ | Research Journal

**Historical simulation** · July 1 to December 31, 2026 · 128 US trading sessions

I built this journal to answer a research question: **Did the revised model reduce drawdowns, and what did it give up when the market recovered?** I compare two portfolio models against the same QQQ investment, after estimated trading costs.

![Simulated growth of 100 for Model 8+, Model 8 and QQQ above the worst daily drawdown for each month](assets/performance.svg)

The lines connect four observations per month. The bars use **every daily close**, including losses between those observations. These are retrospective estimates, not live returns or a forward test.

| July to December | Net return | Max drawdown | Return minus QQQ |
|:--|--:|--:|--:|
| **Model 8+** | **+7.16%** | **-19.04%** | **+16.15 pp** |
| Model 8 | +1.16% | -30.50% | +10.14 pp |
| QQQ | -8.98% | -19.91% | 0.00 pp |

## What the final return misses

**July.** Model 8+ lost 5.53% for the month, more than Model 8's 1.85% loss. Yet at its lowest close it was 19.04% below its running peak, compared with 30.50% for Model 8. Month-end returns alone reverse the impression of which path was riskier.

**October and December.** Model 8+ gained 5.65% in October while QQQ lost 6.66%. In December it lost 10.50% while QQQ gained 0.84%. December erased most of October's relative gain when measured in monthly percentage points.

**What I would test next.** The revised model's drawdown was much smaller than Model 8's but only 0.86 percentage points shallower than QQQ's. I would keep the rules fixed and examine the next recovery in a separate forward sample. Six months cannot establish a persistent advantage.

## Monthly returns

| 2026 | Model 8+ | Model 8 | QQQ | 8+ minus QQQ |
|:---|---:|---:|---:|---:|
| Jul | -5.53% | -1.85% | -5.74% | +0.21 pp |
| Aug | +11.20% | +1.28% | +4.18% | +7.02 pp |
| Sep | +7.76% | +6.97% | +3.31% | +4.44 pp |
| Oct | +5.65% | +5.73% | -6.66% | +12.31 pp |
| Nov | +0.12% | +0.11% | -4.68% | +4.80 pp |
| Dec | -10.50% | -10.12% | +0.84% | -11.34 pp |
| **Period** | **+7.16%** | **+1.16%** | **-8.98%** | **+16.15 pp** |

Returns compound. Differences use unrounded returns in percentage points (pp), not risk-adjusted alpha.

## Sensitivity to execution assumptions

| Six-month net return | Model 8+ | Model 8 | QQQ |
|:--|--:|--:|--:|
| Base case: 10 bp per side | +7.16% | +1.16% | -8.98% |
| Higher costs: 20 bp per side | +5.40% | -0.45% | -9.07% |
| Opening prices only: 10 bp per side | +8.26% | +0.82% | -8.98% |

The higher-cost run pushes Model 8 below zero. Model 8+ stays positive in these scenarios. The opening-price scenario is a pricing sensitivity, not a claim that those fills were obtainable.

## Audit the report

[Method and data gaps](METHOD.md) · [Aggregate observations](data/checkpoints.csv) · [Reporting code](report.py)

With Python 3.10+ and no external dependencies, run from the repository root:

```sh
python3 report.py
python3 -m unittest -v
```

Use `python3 report.py --write` to regenerate the figure. This reproduces the base-case reporting arithmetic from published aggregates, not the underlying investment decisions or sensitivity runs.

Only historical simulations appear here. No live or paper account returns are spliced into the series. The journal contains no trade instructions and is not investment advice.
