from pricing import reference_price, normalise, weighted_median, score_quotes
T = lambda i, p, day=100, term=1, region="us": {"id": i, "sku": "X", "price": p, "term_months": term, "region": region, "day": day}

def test_normalise():
    assert normalise(T("a", 1.0, term=12)) == 1.18
    assert round(normalise(T("a", 0.97, region="eu")), 3) == 1.0

def test_weighted_median():
    assert weighted_median([1, 2, 3], [1, 1, 10]) == 3

def test_outlier_rejected():
    r = reference_price([T("a", 2.0), T("b", 2.1), T("c", 1.9), T("d", 0.2)], "X", 100)
    assert r["rejected"] == ["d"] and 1.9 <= r["reference"] <= 2.1

def test_recency_weighting():
    r = reference_price([T("old", 3.0, day=0), T("new1", 2.0), T("new2", 2.0)], "X", 100, mad_k=99)
    assert r["reference"] == 2.0

def test_unknown_sku():
    assert reference_price([T("a", 1)], "Y", 100) is None

def test_quotes_sorted():
    q = score_quotes([dict(T("a", 2.0), seller="A"), dict(T("b", 1.0), seller="B")], 1.5)
    assert q[0]["seller"] == "B" and q[0]["vs_reference_pct"] == -33.3
