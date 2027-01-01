# How to read the numbers

[Back to the journal](README.md)

## Scope

This is a retrospective reconstruction of two portfolio designs using archived research inputs. July 1, 2026 is a comparison start date, **not** a launch date. The designs were developed with access to parts of this period. Results are neither audited nor out of sample.

The two models and the QQQ benchmark start with the same hypothetical USD 25,000 budget at an index level of 100. There are no deposits or withdrawals. The model portfolios trade whole shares and start in cash until their first eligible rebalance on July 6. The benchmark starts at the July 1 open. The resulting difference in early exposure is part of the comparison.

## Reconstruction notes

| Period | Evidence and treatment |
|:--|:--|
| Jul 1 to Nov 9 | Replayed archived historical decisions with a fresh ledger for each portfolio. A missing ranking on Oct 7 meant holding the prior positions. |
| Nov 10 to Dec 28 | Reconstructed decisions using local market history and records available before each open. Held existing positions when the eligible universe was stale on Dec 14, the Dec 24 record was late, or the Dec 28 record was missing. |
| Dec 29 to Dec 31 | Used pre-open target decisions from a restarted research sequence with limited warm-up. Kept the same simulated capital and holdings across the boundary. No account returns were imported. |

A held position still gains or loses value. A missing decision is not a zero-return day. The input sources change during the period, so this is an estimate rather than an uninterrupted run of one frozen engine.

## Prices, costs and distributions

- **Models:** size at the opening mark and use a later morning price where available, usually around 09:35 New York time. On seven dates with incomplete delayed quotes the whole batch uses opening prices instead. Such fills may be optimistic. The opening-only scenario uses that convention throughout.
- **Trading costs:** charge 10 basis points (0.10%) of notional on each purchase and sale. The stress run uses 20 bp per side and recalculates quantities. These rates are estimates, not broker charges. No additional fixed fee, tax, market impact model or terminal liquidation is included.
- **Financing:** debit balances incur modeled financing where borrowing occurs. Idle cash earns zero. The portfolios may have different exposures, including leverage. QQQ is a reference investment, not a risk-matched benchmark.
- **Model distributions:** apply available split and cash distribution records to existing holdings. Corporate action coverage is incomplete in the reconstructed portion. Unconfirmed distributions receive no credit, which may understate returns. No adjustment can guarantee that all events were captured.
- **QQQ:** fractional buy-and-hold at the first opening price, with the same one-way entry charge. Reinvest recorded distributions at the ex-date close without additional cost. No exit trade at the last close.

## Public data contract

The [CSV](data/checkpoints.csv) splits each month into four consecutive blocks of nearly equal session counts. Each row contains the last trading date, session count, three closing index levels and three within-block minima of daily drawdown. Levels are not share prices. Drawdowns are stored as fractions; for example, -0.05 means a 5% decline.

| Quantity | Calculation |
|:--|:--|
| Index level | 100 times simulated equity divided by initial equity |
| Monthly return | Month-end index divided by prior month-end index, minus one. July starts at 100. |
| Daily drawdown | Closing equity divided by the highest close so far, including initial equity, minus one |
| Worst drawdown in a month | Minimum of the four block minima; the peak does not reset at month-end |
| Relative return | Model return less QQQ return over the same interval, in percentage points |

The chart uses elapsed trading sessions, not calendar days. A checkpoint-only series can miss a peak or trough, so the lower panel uses the supplied daily minima rather than estimating losses from the upper line.

## What is independently checkable?

The public script checks ordering, session counts, index levels, drawdown bounds and consistency with observed checkpoints. Tests compare the published table and chart to the aggregate observations. The daily inputs, exact trades, independent stress runs and original daily minima cannot be reconstructed from these aggregates alone.

A short, retrospectively selected window is exposed to selection bias. The curves do not establish persistent alpha or predict future returns. For general context, see the SEC investor bulletin on [evaluating performance claims](https://www.investor.gov/introduction-investing/general-resources/news-alerts/alerts-bulletins/investor-bulletins-47).
