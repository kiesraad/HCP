from io import BytesIO
from typing import Optional

import pytest

from hcp.eml import EML
from hcp.eml_types import (
    CandidateIdentifier,
    EmlMetadata,
    InvalidEmlException,
    PartyIdentifier,
    ReportingUnitInfo,
    ReportingUnitType,
)
from hcp.xml_parser import _extract_zip_from_name

test_eml_paths = [
    "./test/data/FAKE_TEST_DATA_TK2023_DORDRECHT/Fake_test_data_Telling_TK2023_gemeente_Dordrecht.eml.xml",
    # "./test/data/emls/empty_party_name.eml.xml",
]

expected_emls = [
    EML(
        eml_file_id="510b",
        main_unit_info=ReportingUnitInfo(
            reporting_unit_id=None,
            reporting_unit_name=None,
            reporting_unit_type=None,
            cast=72100,
            total_counted=72065,
            rejected_votes={"ongeldig": 3, "blanco": 2},
            uncounted_votes={
                "geldige stempassen": 72095,
                "geldige volmachtbewijzen": 3,
                "geldige kiezerspassen": 0,
                "toegelaten kiezers": 72098,
                "meer getelde stembiljetten": 0,
                "minder getelde stembiljetten": 28,
                "meegenomen stembiljetten": 23,
                "te weinig uitgereikte stembiljetten": 3,
                "te veel uitgereikte stembiljetten": 0,
                "geen verklaring": 2,
                "andere verklaring": 0,
            },
            votes_per_party={
                PartyIdentifier(1, "Het Verschil"): 25205,
                PartyIdentifier(2, "Kleurenpartij"): 32460,
                PartyIdentifier(3, "Prozen en Poëzie"): 9000,
                PartyIdentifier(4, "Sportpartij"): 5400,
            },
            votes_per_candidate={
                CandidateIdentifier(
                    party=PartyIdentifier(1, "Het Verschil"), cand_id=1
                ): 7080,
                CandidateIdentifier(
                    party=PartyIdentifier(1, "Het Verschil"), cand_id=2
                ): 6480,
                CandidateIdentifier(
                    party=PartyIdentifier(1, "Het Verschil"), cand_id=3
                ): 5280,
                CandidateIdentifier(
                    party=PartyIdentifier(1, "Het Verschil"), cand_id=4
                ): 485,
                CandidateIdentifier(
                    party=PartyIdentifier(1, "Het Verschil"), cand_id=5
                ): 240,
                CandidateIdentifier(
                    party=PartyIdentifier(1, "Het Verschil"), cand_id=6
                ): 2880,
                CandidateIdentifier(
                    party=PartyIdentifier(1, "Het Verschil"), cand_id=7
                ): 1080,
                CandidateIdentifier(
                    party=PartyIdentifier(1, "Het Verschil"), cand_id=8
                ): 1680,
                CandidateIdentifier(
                    party=PartyIdentifier(2, "Kleurenpartij"), cand_id=1
                ): 5880,
                CandidateIdentifier(
                    party=PartyIdentifier(2, "Kleurenpartij"), cand_id=2
                ): 5280,
                CandidateIdentifier(
                    party=PartyIdentifier(2, "Kleurenpartij"), cand_id=3
                ): 4680,
                CandidateIdentifier(
                    party=PartyIdentifier(2, "Kleurenpartij"), cand_id=4
                ): 4080,
                CandidateIdentifier(
                    party=PartyIdentifier(2, "Kleurenpartij"), cand_id=5
                ): 3480,
                CandidateIdentifier(
                    party=PartyIdentifier(2, "Kleurenpartij"), cand_id=6
                ): 2880,
                CandidateIdentifier(
                    party=PartyIdentifier(2, "Kleurenpartij"), cand_id=7
                ): 2280,
                CandidateIdentifier(
                    party=PartyIdentifier(2, "Kleurenpartij"), cand_id=8
                ): 1680,
                CandidateIdentifier(
                    party=PartyIdentifier(2, "Kleurenpartij"), cand_id=9
                ): 1080,
                CandidateIdentifier(
                    party=PartyIdentifier(2, "Kleurenpartij"), cand_id=10
                ): 1140,
                CandidateIdentifier(
                    party=PartyIdentifier(3, "Prozen en Poëzie"), cand_id=1
                ): 3600,
                CandidateIdentifier(
                    party=PartyIdentifier(3, "Prozen en Poëzie"), cand_id=2
                ): 3000,
                CandidateIdentifier(
                    party=PartyIdentifier(3, "Prozen en Poëzie"), cand_id=3
                ): 2400,
                CandidateIdentifier(
                    party=PartyIdentifier(4, "Sportpartij"), cand_id=1
                ): 2400,
                CandidateIdentifier(
                    party=PartyIdentifier(4, "Sportpartij"), cand_id=2
                ): 1800,
                CandidateIdentifier(
                    party=PartyIdentifier(4, "Sportpartij"), cand_id=3
                ): 1200,
            },
        ),
        reporting_units_info={
            "0505::SB1": ReportingUnitInfo(
                reporting_unit_id="0505::SB1",
                reporting_unit_name="Stembureau Binnenstad (postcode: 3331 DA)",
                reporting_unit_type=None,
                cast=72100,
                total_counted=72065,
                rejected_votes={"ongeldig": 3, "blanco": 2},
                uncounted_votes={
                    "geldige stempassen": 72095,
                    "geldige volmachtbewijzen": 3,
                    "geldige kiezerspassen": 0,
                    "toegelaten kiezers": 72098,
                    "meer getelde stembiljetten": 0,
                    "minder getelde stembiljetten": 28,
                    "meegenomen stembiljetten": 23,
                    "te weinig uitgereikte stembiljetten": 3,
                    "te veel uitgereikte stembiljetten": 0,
                    "geen verklaring": 2,
                    "andere verklaring": 0,
                },
                votes_per_party={
                    PartyIdentifier(1, "Het Verschil"): 25205,
                    PartyIdentifier(2, "Kleurenpartij"): 32460,
                    PartyIdentifier(3, "Prozen en Poëzie"): 9000,
                    PartyIdentifier(4, "Sportpartij"): 5400,
                },
                votes_per_candidate={
                    CandidateIdentifier(
                        party=PartyIdentifier(1, "Het Verschil"), cand_id=1
                    ): 7080,
                    CandidateIdentifier(
                        party=PartyIdentifier(1, "Het Verschil"), cand_id=2
                    ): 6480,
                    CandidateIdentifier(
                        party=PartyIdentifier(1, "Het Verschil"), cand_id=3
                    ): 5280,
                    CandidateIdentifier(
                        party=PartyIdentifier(1, "Het Verschil"), cand_id=4
                    ): 485,
                    CandidateIdentifier(
                        party=PartyIdentifier(1, "Het Verschil"), cand_id=5
                    ): 240,
                    CandidateIdentifier(
                        party=PartyIdentifier(1, "Het Verschil"), cand_id=6
                    ): 2880,
                    CandidateIdentifier(
                        party=PartyIdentifier(1, "Het Verschil"), cand_id=7
                    ): 1080,
                    CandidateIdentifier(
                        party=PartyIdentifier(1, "Het Verschil"), cand_id=8
                    ): 1680,
                    CandidateIdentifier(
                        party=PartyIdentifier(2, "Kleurenpartij"), cand_id=1
                    ): 5880,
                    CandidateIdentifier(
                        party=PartyIdentifier(2, "Kleurenpartij"), cand_id=2
                    ): 5280,
                    CandidateIdentifier(
                        party=PartyIdentifier(2, "Kleurenpartij"), cand_id=3
                    ): 4680,
                    CandidateIdentifier(
                        party=PartyIdentifier(2, "Kleurenpartij"), cand_id=4
                    ): 4080,
                    CandidateIdentifier(
                        party=PartyIdentifier(2, "Kleurenpartij"), cand_id=5
                    ): 3480,
                    CandidateIdentifier(
                        party=PartyIdentifier(2, "Kleurenpartij"), cand_id=6
                    ): 2880,
                    CandidateIdentifier(
                        party=PartyIdentifier(2, "Kleurenpartij"), cand_id=7
                    ): 2280,
                    CandidateIdentifier(
                        party=PartyIdentifier(2, "Kleurenpartij"), cand_id=8
                    ): 1680,
                    CandidateIdentifier(
                        party=PartyIdentifier(2, "Kleurenpartij"), cand_id=9
                    ): 1080,
                    CandidateIdentifier(
                        party=PartyIdentifier(2, "Kleurenpartij"), cand_id=10
                    ): 1140,
                    CandidateIdentifier(
                        party=PartyIdentifier(3, "Prozen en Poëzie"), cand_id=1
                    ): 3600,
                    CandidateIdentifier(
                        party=PartyIdentifier(3, "Prozen en Poëzie"), cand_id=2
                    ): 3000,
                    CandidateIdentifier(
                        party=PartyIdentifier(3, "Prozen en Poëzie"), cand_id=3
                    ): 2400,
                    CandidateIdentifier(
                        party=PartyIdentifier(4, "Sportpartij"), cand_id=1
                    ): 2400,
                    CandidateIdentifier(
                        party=PartyIdentifier(4, "Sportpartij"), cand_id=2
                    ): 1800,
                    CandidateIdentifier(
                        party=PartyIdentifier(4, "Sportpartij"), cand_id=3
                    ): 1200,
                },
                has_recounted=True,
            )
        },
        metadata=EmlMetadata(
            creation_date_time="2023-08-28T13:53:27.193",
            authority_id="0505",
            authority_name="Dordrecht",
            election_id="TK2023",
            election_name="Tweede Kamer der Staten-Generaal 2023",
            election_domain=None,
            election_date="2023-11-22",
            contest_identifier="14",
            reporting_unit_amount=1,
            reporting_unit_names={
                "0505::SB1": "Stembureau Binnenstad (postcode: 3331 DA)"
            },
            reporting_unit_zips={"0505::SB1": "3331DA"},
        ),
    ),
]


@pytest.mark.parametrize("eml_path, expected_eml", zip(test_eml_paths, expected_emls))
def test_eml_parsing(eml_path: str, expected_eml: EML) -> None:
    parsed_eml = EML.from_xml(eml_path)
    assert parsed_eml == expected_eml


def test_invalid_eml_id():
    with pytest.raises(InvalidEmlException):
        EML.from_xml("./test/data/emls/invalid_eml_id.eml.xml")


@pytest.mark.parametrize(
    "reporting_unit_name, expected_zip",
    [
        pytest.param(None, None, id="empty_name"),
        pytest.param("De bibliotheek", None, id="without_zipcode"),
        pytest.param("De bibliotheek (postcode: 1234AB)", "1234AB", id="no_space"),
        pytest.param("De bibliotheek (postcode: 1234 AB)", "1234AB", id="space"),
        pytest.param("De bibliotheek (postcode: 1234 ab)", "1234AB", id="lowercase"),
        pytest.param(
            "De bibliotheek (postcode: 1234ab)", "1234AB", id="lowercase_no_space"
        ),
        pytest.param("De bibliotheek postcode: 1234 ab)", None, id="malformed"),
        pytest.param("De bibliotheek (postcode: 123 ab)", None, id="malformed_zip"),
    ],
)
def test_extract_zip_from_name(
    reporting_unit_name: Optional[str], expected_zip: Optional[str]
) -> None:
    assert _extract_zip_from_name(reporting_unit_name) == expected_zip


@pytest.mark.parametrize(
    "type_element, expected_type",
    [
        pytest.param("", None, id="absent"),
        pytest.param(
            "<kr:ReportingUnitType>FixedLocation</kr:ReportingUnitType>",
            ReportingUnitType.FIXEDLOCATION,
            id="fixed_location",
        ),
        pytest.param(
            "<kr:ReportingUnitType>Mobile</kr:ReportingUnitType>",
            ReportingUnitType.MOBILE,
            id="mobile",
        ),
        pytest.param(
            "<kr:ReportingUnitType>Special</kr:ReportingUnitType>",
            ReportingUnitType.SPECIAL,
            id="special",
        ),
        pytest.param(
            "<kr:ReportingUnitType>\n  Mobile </kr:ReportingUnitType>",
            ReportingUnitType.MOBILE,
            id="surrounding_whitespace",
        ),
        pytest.param("<kr:ReportingUnitType/>", None, id="empty"),
        pytest.param(
            "<kr:ReportingUnitType>Unknown</kr:ReportingUnitType>", None, id="unknown"
        ),
    ],
)
def test_reporting_unit_type_parsing(
    type_element: str, expected_type: Optional[ReportingUnitType]
) -> None:
    # This EML has exactly one reporting unit, without a type
    path = "./test/data/emls/recounted_info_eml/not_recounted_dso.eml.xml"
    with open(path, encoding="utf-8") as file:
        content = file.read()

    closing_tag = "</ReportingUnitIdentifier>"
    assert content.count(closing_tag) == 1
    content = content.replace(closing_tag, closing_tag + type_element)

    eml = EML.from_xml(BytesIO(content.encode("utf-8")))

    assert eml.main_unit_info.reporting_unit_type is None
    assert [
        info.reporting_unit_type for info in eml.reporting_units_info.values()
    ] == [expected_type]
