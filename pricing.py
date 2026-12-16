"""Reference price for GPU compute from messy trades, and scoring of RFQ quotes against it.

Trades differ by SKU, contract length, region and how long ago they happened. We normalise
each trade to a base contract ($/GPU-hour, 1-month term, US), weight by recency, reject
outliers with the median absolute deviation, and take a weighted median."""
import math
from statistics import median

TERM_ADJ = {1: 1.00, 3: 1.06, 6: 1.10, 12: 1.18}       # longer terms trade cheaper; scale up to 1-month basis
REGION_ADJ = {"us": 1.00, "eu": 0.97, "apac": 0.95}      # illustrative regional spread
HALF_LIFE_DAYS = 14


def normalise(t):
    return t["price"] * TERM_ADJ[t["term_months"]] / REGION_ADJ[t["region"]]


def weighted_median(values, weights):
    pairs = sorted(zip(values, weights))
    total, acc = sum(weights), 0.0
    for v, w in pairs:
        acc += w
        if acc >= total / 2:
            return v


def reference_price(trades, sku, today, mad_k=3.0):
    pts = [(normalise(t), 0.5 ** ((today - t["day"]) / HALF_LIFE_DAYS), t) for t in trades if t["sku"] == sku]
    if not pts:
        return None
    vals = [p[0] for p in pts]
    med = median(vals)
    mad = median(abs(v - med) for v in vals) or 1e-9
    kept = [p for p in pts if abs(p[0] - med) / (1.4826 * mad) <= mad_k]
    rejected = [p[2]["id"] for p in pts if p not in kept]
    ref = weighted_median([p[0] for p in kept], [p[1] for p in kept])
    return {"sku": sku, "reference": round(ref, 3), "trades_used": len(kept), "rejected": rejected}


def score_quotes(quotes, ref):
    out = []
    for q in quotes:
        norm = normalise(q)
        out.append({"seller": q["seller"], "quoted": q["price"], "normalised": round(norm, 3),
                    "vs_reference_pct": round(100 * (norm - ref) / ref, 1)})
    return sorted(out, key=lambda x: x["normalised"])
