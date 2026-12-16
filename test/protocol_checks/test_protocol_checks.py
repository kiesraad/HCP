from typing import List, Literal

import pytest

from hcp import protocol_checks
from hcp.eml_types import (
    PartyDifferenceConfig,
    PartyIdentifier,
    ReportingUnitInfo,
    VoteDifferenceAmount,
    VoteDifferencePercentage,
)

ru_zero_votes = ReportingUnitInfo(
    reporting_unit_id=None,
    reporting_unit_name=None,
    reporting_unit_type=None,
    cast=0,
    total_counted=0,
    rejected_votes={"ongeldig": 0, "blanco": 0},
    uncounted_votes={},
    votes_per_party={},
    votes_per_candidate={},
)

ru_some_votes = ReportingUnitInfo(
    reporting_unit_id=None,
    reporting_unit_name=None,
    reporting_unit_type=None,
    cast=0,
    total_counted=1_000_000,
    rejected_votes={"ongeldig": 1, "blanco": 2},
    uncounted_votes={},
    votes_per_party={},
    votes_per_candidate={},
)


@pytest.mark.parametrize(
    "data, expected", [(ru_zero_votes, True), (ru_some_votes, False)]
)
def test_check_zero_votes(data: ReportingUnitInfo, expected: bool) -> None:
    assert protocol_checks.check_zero_votes(data) == expected


ru_two_difference = ReportingUnitInfo(
    reporting_unit_id=None,
    reporting_unit_name=None,
    reporting_unit_type=None,
    cast=0,
    total_counted=1_000_000,
    rejected_votes={"ongeldig": 1, "blanco": 2},
    uncounted_votes={"toegelaten kiezers": 1_000_005},
    votes_per_party={},
    votes_per_candidate={},
)

ru_two_difference_less = ReportingUnitInfo(
    reporting_unit_id=None,
    reporting_unit_name=None,
    reporting_unit_type=None,
    cast=0,
    total_counted=1_000_000,
    rejected_votes={"ongeldig": 1, "blanco": 2},
    uncounted_votes={"toegelaten kiezers": 1_000_001},
    votes_per_party={},
    votes_per_candidate={},
)

ru_zero_difference = ReportingUnitInfo(
    reporting_unit_id=None,
    reporting_unit_name=None,
    reporting_unit_type=None,
    cast=0,
    total_counted=1_000_000,
    rejected_votes={"ongeldig": 1, "blanco": 2},
    uncounted_votes={"toegelaten kiezers": 1_000_003},
    votes_per_party={},
    votes_per_candidate={},
)


@pytest.mark.parametrize(
    "data, expected",
    [(ru_two_difference, 2), (ru_two_difference_less, 2), (ru_zero_difference, 0)],
)
def test_check_inexplicable_difference(data: ReportingUnitInfo, expected: int) -> None:
    assert protocol_checks.check_vote_difference(data) == expected


ru_3pc_invalid_votes = ReportingUnitInfo(
    reporting_unit_id=None,
    reporting_unit_name=None,
    reporting_unit_type=None,
    cast=0,
    total_counted=97,
    rejected_votes={"ongeldig": 3, "blanco": 0},
    uncounted_votes={"geen verklaring": 0},
    votes_per_party={},
    votes_per_candidate={},
)

ru_1pc_invalid_votes = ReportingUnitInfo(
    reporting_unit_id=None,
    reporting_unit_name=None,
    reporting_unit_type=None,
    cast=0,
    total_counted=99,
    rejected_votes={"ongeldig": 1, "blanco": 0},
    uncounted_votes={"geen verklaring": 0},
    votes_per_party={},
    votes_per_candidate={},
)

ru_3pc_blank_votes = ReportingUnitInfo(
    reporting_unit_id=None,
    reporting_unit_name=None,
    reporting_unit_type=None,
    cast=0,
    total_counted=97,
    rejected_votes={"ongeldig": 0, "blanco": 3},
    uncounted_votes={"geen verklaring": 0},
    votes_per_party={},
    votes_per_candidate={},
)

ru_1pc_blank_votes = ReportingUnitInfo(
    reporting_unit_id=None,
    reporting_unit_name=None,
    reporting_unit_type=None,
    cast=0,
    total_counted=99,
    rejected_votes={"ongeldig": 0, "blanco": 1},
    uncounted_votes={"geen verklaring": 0},
    votes_per_party={},
    votes_per_candidate={},
)


@pytest.mark.parametrize(
    "data, kind, threshold_pct, expected",
    [
        (ru_1pc_blank_votes, "blanco", 3.0, None),
        (ru_3pc_blank_votes, "blanco", 3.0, 3.0),
        (ru_1pc_invalid_votes, "ongeldig", 3.0, None),
        (ru_3pc_invalid_votes, "ongeldig", 3.0, 3.0),
    ],
)
def test_check_too_many_rejected_votes(
    data: ReportingUnitInfo,
    kind: Literal["blanco", "ongeldig"],
    threshold_pct: float,
    expected: bool,
) -> None:
    assert (
        protocol_checks.check_too_many_rejected_votes(data, kind, threshold_pct)
        == expected
    )


def test_check_invalid_kind_passed_too_many_rejected_votes():
    ru = ReportingUnitInfo(None, None, None, 0, 0, {}, {}, {}, {})
    with pytest.raises(ValueError):
        protocol_checks.check_too_many_rejected_votes(ru, "INVALID_KIND", 0)


ru_2pc_differences = ReportingUnitInfo(
    reporting_unit_id=None,
    reporting_unit_name=None,
    reporting_unit_type=None,
    cast=0,
    total_counted=94,
    rejected_votes={"ongeldig": 2, "blanco": 2},
    uncounted_votes={
        "toegelaten kiezers": 92,
        "meegenomen stembiljetten": 1,
        "andere verklaring": 1,
    },
    votes_per_party={},
    votes_per_candidate={},
)

ru_5_lost_votes = ReportingUnitInfo(
    reporting_unit_id=None,
    reporting_unit_name=None,
    reporting_unit_type=None,
    cast=0,
    total_counted=110,
    rejected_votes={"ongeldig": 1, "blanco": 0},
    uncounted_votes={
        "toegelaten kiezers": 116,
        "geen verklaring": 3,
        "te weinig uitgereikte stembiljetten": 2,
    },
    votes_per_party={},
    votes_per_candidate={},
)


@pytest.mark.parametrize(
    "data, threshold_pct, threshold, expected",
    [
        (
            ru_2pc_differences,
            2.0,
            10,
            VoteDifferencePercentage(value=6 / 98 * 100),
        ),
        (ru_zero_votes, 2.0, 10, None),
        (ru_5_lost_votes, 5.0, 5, VoteDifferenceAmount(value=5)),
    ],
)
def test_check_too_many_differences(
    data: ReportingUnitInfo, threshold_pct: float, threshold: int, expected: bool
) -> None:
    assert (
        protocol_checks.check_too_many_differences(data, threshold_pct, threshold)
        == expected
    )


mu_50_pct_difference = ReportingUnitInfo(
    reporting_unit_id=None,
    reporting_unit_name=None,
    reporting_unit_type=None,
    cast=0,
    total_counted=218,
    rejected_votes={"ongeldig": 20, "blanco": 10},
    uncounted_votes={"meegenomen stembiljetten": 1, "andere verklaring": 1},
    votes_per_party={
        PartyIdentifier(1, None): 118,
        PartyIdentifier(2, "B"): 50,
        PartyIdentifier(3, "C"): 50,
    },
    votes_per_candidate={},
)

ru_50_pct_difference = ReportingUnitInfo(
    reporting_unit_id=None,
    reporting_unit_name=None,
    reporting_unit_type=None,
    cast=0,
    total_counted=22,
    rejected_votes={"ongeldig": 20, "blanco": 20},
    uncounted_votes={"meegenomen stembiljetten": 1, "andere verklaring": 0},
    votes_per_party={
        PartyIdentifier(1, None): 2,
        PartyIdentifier(2, "B"): 10,
        PartyIdentifier(3, "C"): 10,
    },
    votes_per_candidate={},
)

ru_46_pct_difference = ReportingUnitInfo(
    reporting_unit_id=None,
    reporting_unit_name=None,
    reporting_unit_type=None,
    cast=0,
    total_counted=23,
    rejected_votes={"ongeldig": 20, "blanco": 20},
    uncounted_votes={"meegenomen stembiljetten": 1, "andere verklaring": 0},
    votes_per_party={
        PartyIdentifier(1, None): 3,
        PartyIdentifier(2, "B"): 10,
        PartyIdentifier(3, "C"): 10,
    },
    votes_per_candidate={},
)


@pytest.mark.parametrize(
    "main_unit, reporting_unit, config, expected",
    [
        (
            mu_50_pct_difference,
            ru_50_pct_difference,
            PartyDifferenceConfig(
                percentage_value=50.0,
                minimum_party_votes=None,
                minimum_municipality_votes=None,
            ),
            ["Lijst 1 (-50.1%)"],
        ),
        (
            mu_50_pct_difference,
            ru_46_pct_difference,
            PartyDifferenceConfig(
                percentage_value=50.0,
                minimum_party_votes=None,
                minimum_municipality_votes=None,
            ),
            [],
        ),
    ],
)
def test_check_parties_with_large_percentage_difference(
    main_unit: ReportingUnitInfo,
    reporting_unit: ReportingUnitInfo,
    config: PartyDifferenceConfig,
    expected: List[str],
) -> None:
    assert (
        protocol_checks.check_parties_with_large_percentage_difference(
            main_unit, reporting_unit, config
        )
        == expected
    )


def test_check_large_percentage_few_votes() -> None:
    mu = ReportingUnitInfo(
        reporting_unit_id=None,
        reporting_unit_name=None,
        reporting_unit_type=None,
        cast=0,
        total_counted=5,
        rejected_votes={"ongeldig": 1, "blanco": 1},
        uncounted_votes={"meegenomen stembiljetten": 1, "andere verklaring": 1},
        votes_per_party={
            PartyIdentifier(1, None): 4,
            PartyIdentifier(2, "B"): 2,
        },
        votes_per_candidate={},
    )

    ru1 = ReportingUnitInfo(
        reporting_unit_id=None,
        reporting_unit_name=None,
        reporting_unit_type=None,
        cast=0,
        total_counted=4,
        rejected_votes={"ongeldig": 1, "blanco": 1},
        uncounted_votes={"meegenomen stembiljetten": 1, "andere verklaring": 1},
        votes_per_party={
            PartyIdentifier(1, None): 4,
            PartyIdentifier(2, "B"): 0,
        },
        votes_per_candidate={},
    )

    # Without any filtering on minimum votes list 1 will be a large percentage difference (4 compared to (4-4) in the MU, +100%)
    # and list 2 will also be a large percentage difference (0 compared to 2 in the MU, -200%)
    assert protocol_checks.check_parties_with_large_percentage_difference(
        mu,
        ru1,
        PartyDifferenceConfig(
            percentage_value=50.0,
            minimum_party_votes=None,
            minimum_municipality_votes=None,
        ),
    ) == ["B (-200.0%)", "Lijst 1 (100.0%)"]

    # Setting the minimum party votes to 4 removes 'B' from the results
    assert protocol_checks.check_parties_with_large_percentage_difference(
        mu,
        ru1,
        PartyDifferenceConfig(
            percentage_value=50.0,
            minimum_party_votes=4,
            minimum_municipality_votes=None,
        ),
    ) == ["Lijst 1 (100.0%)"]

    # And also setting the municipality votes to 7 makes both disappear
    assert (
        protocol_checks.check_parties_with_large_percentage_difference(
            mu,
            ru1,
            PartyDifferenceConfig(
                percentage_value=50.0,
                minimum_party_votes=4,
                minimum_municipality_votes=7,
            ),
        )
        == []
    )

    # While smaller values keep both results
    assert protocol_checks.check_parties_with_large_percentage_difference(
        mu,
        ru1,
        PartyDifferenceConfig(
            percentage_value=50.0,
            minimum_party_votes=0,
            minimum_municipality_votes=1,
        ),
    ) == ["B (-200.0%)", "Lijst 1 (100.0%)"]
