from iack.metrics.status import pillar_scores, pillar_status, run_state


def metric(domain, score, weight):
    return {"domain": domain, "score": score, "weight": weight}


def test_pillar_score_is_weighted_average_of_all_metrics():
    scores = pillar_scores(
        [
            metric("integrity", 0.9, 0.25),
            metric("Integrity", 0.5, 0.25),
            metric("key_management", 0.8, 0.5),
        ]
    )
    assert scores == {"integrity": 70, "key_management": 80}


def test_pillar_weights_are_normalised_within_the_pillar():
    scores = pillar_scores([metric("authenticity", 1.0, 0.3), metric("authenticity", 0.0, 0.1)])
    assert scores["authenticity"] == 75


def test_zero_weights_fall_back_to_plain_average():
    scores = pillar_scores([metric("confidentiality", 0.6, 0), metric("confidentiality", 0.8, 0)])
    assert scores == {"confidentiality": 70}


def test_last_metric_does_not_overwrite_earlier_ones():
    scores = pillar_scores([metric("integrity", 1.0, 0.125), metric("integrity", 0.2, 0.125)])
    assert scores["integrity"] == 60


def test_pillar_status_bands():
    assert pillar_status(None) == "not-measured"
    assert pillar_status(85) == "good"
    assert pillar_status(84) == "watch"
    assert pillar_status(70) == "watch"
    assert pillar_status(69) == "action"


def test_run_state():
    assert run_state(60, 0) == "Passed"
    assert run_state(70, 2) == "Review"
    assert run_state(69, 1) == "Action Required"
    assert run_state(90, 3) == "Action Required"
