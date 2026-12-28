from rankings import percentile, weighted_overall

def test_percentile_higher_is_better():
    peers = [30, 32, 34, 36] # vertical jumps
    assert percentile(36, peers, higher_is_better=True) == 100
    assert percentile(30, peers, higher_is_better=True) == 0
    assert percentile(34, peers, higher_is_better=True) == 66.7

def test_percentile_lower_is_better():
    peers = [4.44, 4.52, 4.61, 5.21] # 40-yard dash times
    assert percentile(4.44, peers, higher_is_better=False) == 100
    assert percentile(5.21, peers, higher_is_better=False) == 0

def test_percentile_missing_data():
    assert percentile(None, [1, 2, 3]) is None
    assert percentile(5, [5]) is None # no peers to compare against

def test_weighted_overall():
    scores = {"measurables": 80, "production": 60, "film": 90}
    # 0.40*80 + 0.35*60 + 0.25*90 = 75.5
    assert weighted_overall(scores) == 75.5

def test_weighted_overall_missing_component():
    scores = {"measurables": 80, "production": None, "film": 90}
    # Re-weighted: (0.40*80 + 0.25*90) / 0.65 = 83.8
    assert weighted_overall(scores) == 83.8
    assert weighted_overall({"measurables": None, "production": None, "film": None}) is None
