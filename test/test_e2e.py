import csv
from pathlib import Path
from typing import List, Optional, Set

import pytest

from hcp.main import create_csv_files


def test_create_csv_files_a_b(tmp_path: Path) -> None:
    """Tests the controlprotocol from front to back, including reading all files from disk and writing result files.

    This test case is slightly more involved and tries to trigger each warning at least once,
    except for the switched candidates.
    """
    path_to_eml = "./test/data/e2e/FAKE_TEST_DATA_Telling_GR2026_Juinen_DSO.eml.xml"

    temp_out_a = tmp_path / "a.csv"
    temp_out_b = tmp_path / "b.csv"
    temp_out_c = tmp_path / "c.csv"

    create_csv_files(
        path_to_eml,
        str(temp_out_a),
        str(temp_out_b),
        str(temp_out_c),
    )

    # Result since we do not know if there has been a recount
    with open(temp_out_a) as file:
        # We skip the first few lines since the version can and will change
        content = "".join(file.readlines()[3:])
        expected = (
            "EML datum/tijd;2026-01-16T09:14:34.838\n"
            "Verkiezing;Gemeenteraad Juinen 2026\n"
            "Datum;2026-03-18\n"
            "Kieskringnummer;geen\n"
            "Gemeentenummer;9999\n"
            "\n"
            "Verkiezingnummer;Type;Kieskringnummer;Gemeentenummer;Gemeentenaam;Stembureaunummer;Stembureaunaam;Niet onderzocht telverschil;Al herteld;Samenvatting\n"
            "GR2026_Juinen;A;geen;9999;Juinen;1;Purmerland;545;;Er is een verschil tussen het aantal toegelaten kiezers en het aantal getelde stembiljetten van 545. Volgens het GSB is dit niet herteld of onderzocht.\n"
        )
        assert content == expected

    with open(temp_out_b) as file:
        # We skip the first few lines since the version can and will change
        content = "".join(file.readlines()[3:])
        expected = (
            "EML datum/tijd;2026-01-16T09:14:34.838\n"
            "Verkiezing;Gemeenteraad Juinen 2026\n"
            "Datum;2026-03-18\n"
            "Kieskringnummer;geen\n"
            "Gemeentenummer;9999\n"
            "\n"
            "Verkiezingnummer;Type;Kieskringnummer;Gemeentenummer;Gemeentenaam;Stembureaunummer;Stembureaunaam;Stembureau met nul stemmen;Stembureau >=3.0% ongeldig;Stembureau >=3.0% blanco;Stembureau >=15 of >=2.0% verschil tussen toegelaten kiezers en uitgebrachte stemmen;Stembureau met lijst >=50.0% afwijking;Mogelijk verwisselde kandidaten;Al herteld;Samenvatting\n"
            "GR2026_Juinen;B;geen;9999;Juinen;1;Purmerland;;ja (3.1%);ja (5.3%);ja (545);;;;Er is een hoog percentage ongeldige stemmen (3.1%). Daarnaast is er een hoog percentage blanco stemmen (5.3%). Ook is er een groot verschil tussen het aantal toegelaten kiezers en het aantal uitgebrachte stemmen (545).\n"
            "GR2026_Juinen;B;geen;9999;Juinen;2;Grootschermer;ja;;;ja (4605);;;ja;Er is een aantal uitgebrachte stemmen van 0. Daarnaast is er een groot verschil tussen het aantal toegelaten kiezers en het aantal uitgebrachte stemmen (4605).\n"
            "GR2026_Juinen;B;geen;9999;Juinen;3;Middenbeemster;;;;ja (1005);Het Verschil (140.6%);;ja;Er is een groot verschil tussen het aantal toegelaten kiezers en het aantal uitgebrachte stemmen (1005). Daarnaast is er een opmerkelijk grote afwijking ten opzichte van het gemeentegemiddelde bij de volgende partijen: Het Verschil (140.6%).\n"
        )
        assert content == expected


def _vote_group(votes: List[int]) -> str:
    """Votes for a single party, where `votes` contains the votes per candidate."""
    candidates = "".join(f"""
        <Selection>
            <Candidate><CandidateIdentifier Id="{id}"/></Candidate>
            <ValidVotes>{amount}</ValidVotes>
        </Selection>""" for id, amount in enumerate(votes, start=1))
    return f"""
        <Selection>
            <AffiliationIdentifier Id="1">
                <RegisteredName>Testpartij</RegisteredName>
            </AffiliationIdentifier>
            <ValidVotes>{sum(votes)}</ValidVotes>
        </Selection>{candidates}
        <Cast>{sum(votes)}</Cast>
        <TotalCounted>{sum(votes)}</TotalCounted>
        <RejectedVotes ReasonCode="blanco">0</RejectedVotes>
        <RejectedVotes ReasonCode="ongeldig">0</RejectedVotes>
        <UncountedVotes ReasonCode="toegelaten kiezers">{sum(votes)}</UncountedVotes>"""


def _neighbourhood_eml(type_of_sb5: Optional[str]) -> str:
    """EML with five reporting units in one neighbourhood (SB1 to SB5), and one
    large reporting unit (SB6) outside of it. Only the type of SB5 is variable.

    Candidates 1 and 2 are switched in SB1 compared to the rest of the neighbourhood.
    However, SB6 dominates the municipality and votes like SB1, so compared to the
    municipality it is SB2 to SB5 which look switched.
    """
    votes = {
        1: [2, 40, 58],
        2: [40, 2, 58],
        3: [40, 2, 58],
        4: [40, 2, 58],
        5: [40, 2, 58],
        6: [100, 2000, 2900],
    }
    reporting_units = ""
    for number, unit_votes in votes.items():
        zip_code = " (postcode: 1234 AB)" if number != 6 else ""
        unit_type = type_of_sb5 if number == 5 else "FixedLocation"
        type_element = (
            f"<kr:ReportingUnitType>{unit_type}</kr:ReportingUnitType>"
            if unit_type
            else ""
        )
        reporting_units += f"""
    <ReportingUnitVotes>
        <ReportingUnitIdentifier Id="9999::SB{number}">Locatie {number}{zip_code}</ReportingUnitIdentifier>
        {type_element}{_vote_group(unit_votes)}
    </ReportingUnitVotes>"""

    total = [sum(candidate) for candidate in zip(*votes.values())]
    return f"""<!-- This is TESTDATA and not a real election result -->
<EML xmlns="urn:oasis:names:tc:evs:schema:eml"
    xmlns:kr="http://www.kiesraad.nl/extensions" Id="510b" SchemaVersion="5">
    <ManagingAuthority>
        <AuthorityIdentifier Id="9999">Juinen</AuthorityIdentifier>
    </ManagingAuthority>
    <kr:Schema Version="1.3"/>
    <kr:CreationDateTime>2027-03-17T22:00:00.000</kr:CreationDateTime>
    <Count><Election>
    <ElectionIdentifier Id="PS2027_Juinen">
        <ElectionName>Provinciale Staten Juinen 2027</ElectionName>
        <kr:ElectionDate>2027-03-17</kr:ElectionDate>
    </ElectionIdentifier>
    <Contests><Contest>
    <ContestIdentifier Id="geen"/>
    <TotalVotes>{_vote_group(total)}
    </TotalVotes>{reporting_units}
    </Contest></Contests>
    </Election></Count>
</EML>"""


@pytest.mark.parametrize(
    "type_of_sb5, expected_switched",
    [
        # Five reporting units in the neighbourhood, so it is used as reference
        pytest.param("FixedLocation", {"1"}, id="fixed_location"),
        pytest.param(None, {"1"}, id="absent"),
        # Only four are left, so we fall back to the municipality
        pytest.param("Mobile", {"2", "3", "4", "5"}, id="mobile"),
        pytest.param("Special", {"2", "3", "4", "5"}, id="special"),
    ],
)
def test_reporting_unit_type_determines_reference_group(
    tmp_path: Path, type_of_sb5: Optional[str], expected_switched: Set[str]
) -> None:
    eml_path = tmp_path / "telling.eml.xml"
    eml_path.write_text(_neighbourhood_eml(type_of_sb5), encoding="utf-8")
    path_b = tmp_path / "b.csv"

    create_csv_files(
        str(eml_path),
        str(tmp_path / "a.csv"),
        str(path_b),
        str(tmp_path / "c.csv"),
        "./test/data/neighbourhood_files/valid.csv",
    )

    with open(path_b, newline="", encoding="utf-8") as file:
        # The first 9 lines contain metadata, after which the actual table starts
        rows = list(csv.DictReader(file.readlines()[9:], delimiter=";"))

    switched = {
        row["Stembureaunummer"]
        for row in rows
        if row["Mogelijk verwisselde kandidaten"]
    }
    assert switched == expected_switched
