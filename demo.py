import json
from pricing import reference_price, score_quotes
d = json.load(open("data/trades.json"))
r = reference_price(d["trades"], "H100-SXM", today=100)
print(f"H100-SXM reference: ${r['reference']}/GPU-hr (1-month, US basis) from {r['trades_used']} trades; rejected outliers: {r['rejected']}")
print("\nRFQ quotes, normalised to the same basis:")
for q in score_quotes(d["quotes"], r["reference"]):
    print(f"  {q['seller']}: quoted ${q['quoted']} -> ${q['normalised']}  ({q['vs_reference_pct']:+}% vs reference)")
