# GPU compute reference price and RFQ scoring

**An independent proof of concept for Stoa, built by Soham Umap ([Narrator Systems](https://narrator.systems)).**

> I am not affiliated with Stoa. I read your public site and launch post, worked out a problem I think you are likely to face as you grow, and built a small working answer to it. Everything here runs on made-up sample data. Nothing comes from your systems.

## What I understand you do

Stoa runs a marketplace for GPU compute, where buyers and sellers trade capacity and request quotes, with the aim of transparent pricing for compute.

## The problem I think you face

A compute market needs a price everyone trusts, but GPU trades are messy. Contracts differ in length and region, a fire sale or a typo can print a price far from the market, and old trades should count less than this week's. Without a careful reference price, buyers can't tell whether a quote is good, and sellers can't price with confidence.

## What this proof of concept does

- Normalises every trade to one basis: dollars per GPU-hour on a 1-month US contract, using term and region adjustments.
- Weights trades by recency with a 14-day half-life.
- Rejects outliers with a median-absolute-deviation filter and takes a weighted median, which one bad print can't move.
- Scores incoming RFQ quotes on the same basis and shows each one as a percentage above or below the reference.

## How it works

```mermaid
flowchart TD
    A[Raw trades: SKU, price, term, region, date] --> B[Normalise to $/GPU-hr, 1-month, US]
    B --> C[Recency weight: 14-day half-life]
    C --> D[MAD outlier filter]
    D -->|outlier| X[Reject and log trade id]
    D -->|kept| E[Weighted median]
    E --> F[Reference price per SKU]
    G[RFQ quotes] --> H[Normalise the same way]
    F --> I[Compare: % vs reference]
    H --> I
    I --> J[Ranked quotes for the buyer]
```

## Architecture

```mermaid
flowchart LR
    TR[(Trade tape)] --> RP[pricing.reference_price]
    ADJ[(Term and region tables)] --> RP
    RP --> IDX[Published index per SKU]
    RFQ[Incoming quotes] --> SQ[pricing.score_quotes]
    IDX --> SQ
    SQ --> UI[Buyer view]
```

## Run it

Needs Python 3.10 or newer. No other packages are needed except `pytest` for the tests.

```bash
python3 demo.py          # runs the end-to-end demo on the sample data
python3 -m pytest -q     # runs the tests (6 passed)
```

## Demo output

```text
H100-SXM reference: $2.062/GPU-hr (1-month, US basis) from 4 trades; rejected outliers: ['t4', 't6']

RFQ quotes, normalised to the same basis:
  Seller A: quoted $1.79 -> $2.112  (+2.4% vs reference)
  Seller C: quoted $1.95 -> $2.176  (+5.5% vs reference)
  Seller B: quoted $2.25 -> $2.25  (+9.1% vs reference)
```

## What's in the repo

| File | What it does |
|---|---|
| `pricing.py` | Normalisation, weighted median, outlier filter, reference price and quote scoring |
| `data/trades.json` | Made-up H100 and A100 trades and three quotes |
| `demo.py` | Builds the H100 reference and ranks the quotes |
| `tests/` | Tests for normalisation, outliers, recency and scoring |

## What I inferred, and the limits

I inferred this from Stoa's public description of a GPU compute marketplace. The term and region adjustments and all prices are made up; in practice they'd be fitted from your own trade history and published with their method so the index is auditable.

This is a starting point, sized to show the approach in an afternoon's read, not a finished product. In a real engagement I would build it against your actual stack, data and edge cases.

## Work with me

I'm Soham Umap, founder of [Narrator Systems](https://narrator.systems). I build practical AI agents and automation, and I'd be glad to take this further with your team, whether that means hardening this idea, building something adjacent, or a written review of where your product could improve.

- Website: [narrator.systems](https://narrator.systems)
- GitHub: [@Sohamumap](https://github.com/Sohamumap)
