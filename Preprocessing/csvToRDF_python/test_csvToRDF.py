# /// script
# requires-python = ">=3.11"
# dependencies = ["rdflib>=7,<8", "python-dateutil>=2.8", "pytest>=8"]
# ///
"""Checks for csvToRDF.py against the minimal Washington sample in gwfp/.

The fixture is the repository's own GWFP_Ledger_C_minimal.csv with its config.
test_expected_Ledger_minimal.nt holds its conversion as reviewed on 2026-09-23;
the revenue and expense values in it were recomputed by hand from the CSV.
Run with: uv run test_csvToRDF.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest
from rdflib import RDF, Graph, URIRef
from rdflib.namespace import DCTERMS

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True  # keep __pycache__ out of the data repository

import csvToRDF  # noqa: E402

CONFIG = HERE / "gwfp" / "csvToRDF_config__Ledger_minimal.json"
EXPECTED = HERE / "test_expected_Ledger_minimal.nt"
BK = csvToRDF.BK
DEPCHA = csvToRDF.DEPCHA


@pytest.fixture(scope="module")
def converted() -> tuple[Graph, csvToRDF.Report, csvToRDF.Config]:
    if not CONFIG.is_file() or not EXPECTED.is_file():
        pytest.fail(f"fixture missing: {CONFIG} or {EXPECTED}")
    config = csvToRDF.load_config(CONFIG)
    graph, report = csvToRDF.convert(config)
    return graph, report, config


def test_matches_expected_triples(
    converted: tuple[Graph, csvToRDF.Report, csvToRDF.Config],
) -> None:
    graph, report, _ = converted
    actual = {t for t in graph if t[1] != DCTERMS.modified}  # date of the run
    expected = set(Graph().parse(EXPECTED, format="nt"))
    missing = expected - actual
    extra = actual - expected
    assert not missing and not extra, (
        f"missing {sorted(missing)[:5]}, unexpected {sorted(extra)[:5]}"
    )
    assert report.errors == []


def test_agent_references_resolve(
    converted: tuple[Graph, csvToRDF.Report, csvToRDF.Config],
) -> None:
    graph, _, config = converted
    agents = set(graph.subjects(RDF.type, BK.EconomicAgent))
    targets = {o for p in (BK.to, BK["from"]) for o in graph.objects(None, p)}
    assert targets and targets <= agents
    for agent in agents - {
        URIRef(f"{config.base_url}{config.context}#{config.holder_id}")
    }:
        assert str(agent).startswith(f"{config.base_url}{config.pid}#")


def test_header_states_model_version(
    converted: tuple[Graph, csvToRDF.Report, csvToRDF.Config],
) -> None:
    graph, _, config = converted
    assert (
        URIRef(config.base_url + config.pid),
        DCTERMS.conformsTo,
        csvToRDF.MODEL_VERSION_IRI,
    ) in graph


def test_aggregations_follow_transfers_to_and_from_holder(
    converted: tuple[Graph, csvToRDF.Report, csvToRDF.Config],
) -> None:
    """Recompute revenue and expenses from the graph by the definition in depcha-TORDF.xsl."""
    graph, _, config = converted
    holder = URIRef(f"{config.base_url}{config.context}#{config.holder_id}")
    main = config.currencies[0].unit
    divisor = {
        f"#{c.unit}": c.divisor or 1.0
        for c in config.currencies
        if c.unit == main or c.converts_to == main
    }
    sums: dict[tuple[str, str], float] = {}
    for transaction in graph.subjects(RDF.type, BK.Transaction):
        when = graph.value(transaction, BK.when)
        for transfer in graph.objects(transaction, BK.consistsOf):
            if (transfer, BK.to, holder) in graph:
                side = "revenue"
            elif (transfer, BK["from"], holder) in graph:
                side = "expenses"
            else:
                continue
            if when is None:
                continue
            for money in graph.objects(transfer, BK.transfers):
                unit = "#" + str(graph.value(money, BK.unit)).split("#")[-1]
                if unit in divisor:
                    key = (str(when)[:4], side)
                    sums[key] = (
                        sums.get(key, 0.0)
                        + float(graph.value(money, BK.quantity)) / divisor[unit]
                    )
    for aggregation in graph.subjects(RDF.type, DEPCHA.Aggregation):
        year = str(graph.value(aggregation, DEPCHA.date))
        for side in ("revenue", "expenses"):
            stated = float(graph.value(aggregation, DEPCHA[side]))
            assert stated == pytest.approx(sums.get((year, side), 0.0)), (year, side)


@pytest.mark.parametrize(
    ("listed", "folio", "expected"),
    [
        # Ledger A, T10719: three amounts, the last is the booked one
        (["28, 18, 30", "13, 18, 4", "8, 11, 1"], ["30", "4", "1"], ["30", "4", "1"]),
        # Ledger A, T4098 and T10821: fractions, and a currency before the amount
        (
            ["19, 57", "13, 14", "7.75, 4.25"],
            ["19", "13", "7 3/4"],
            ["19", "13", "7.75"],
        ),
        (["820, 200", "0, 0", "0, 0"], ["Currency 820", "", ""], ["820", "0", "0"]),
        # Ledger A, T5373 and T13320: units without or after a figure
        (["3, 3", "15, 0", "0, 0"], ["3", "S.", "d."], ["3", "0", "0"]),
        (["1, 885", "0, 13", "5, 5"], ["885", "13s", "5d"], ["885", "13", "5"]),
        # Ledger A, T11349: a folio without amounts decides nothing
        (["926, 52", "", ""], ["", "", ""], None),
    ],
)
def test_booked_amount_of_a_cell_with_several(
    listed: list[str], folio: list[str], expected: list[str] | None
) -> None:
    assert csvToRDF.booked_amounts(listed, folio) == expected


@pytest.mark.parametrize(
    ("money", "folio", "expected"),
    [
        # Ledger A, T126: only the folio has the price
        (["", "", ""], ["70", "0", "0"], [70, 0, 0]),
        # Ledger A, T718 and T3245: one column too far left and right
        (["7", "6", ""], ["", "7", "6"], [0, 7, 6]),
        (["", "4", "17", "6"], ["4", "17", "6", ""], [4, 17, 6, 0]),
        # Ledger A, T3805 and T710: equal, and another figure, which stays
        (["52", "4", "0,5"], ["52", "4", "01.Feb"], None),
        (["255", "6", "3"], ["225", "6", "3"], None),
        # Ledger A, T4128: a folio with units alone gives nothing
        (["", "", ""], ["£", "s", "d"], None),
        # Ledger C, T542 and T101: the same amount in pounds and dollars, one of them booked
        (
            ["372", "16", "10", "1242", "80"],
            ["", "", "", "$1242", "80"],
            [0, 0, 0, 1242, 80],
        ),
        (["36", "", "", "120", ""], ["36", "", "", "", ""], [36, 0, 0, 0, 0]),
        # Ledger B, T3237: a currency before the amount
        (["209", "0", "2"], ["Virga Cy. 209", "0", "2"], None),
        # Ledger C, T324, T826 and T187: a mark where a column has nothing
        (["900", "0", "0", "3000", "0"], ["900", "“", "“", "", ""], [900, 0, 0, 0, 0]),
        (["50", "5", "0", "134", "0"], ["", "", "", "134", "“"], [0, 0, 0, 134, 0]),
        (["", "", ""], ["150", "“", "“"], [150, 0, 0]),
        # Ledger A, T10020: the units after the figures
        (["", "", ""], ["741", "8s.", "7 1/2d."], [741, 8, 7.5]),
    ],
)
def test_amount_from_the_folio(
    money: list[str], folio: list[str], expected: list[float] | None
) -> None:
    config = csvToRDF.load_config(HERE / "gwfp" / "csvToRDF_config__Ledger_C.json")
    given = csvToRDF.amount_from_folio(money, folio, config.currencies)
    assert given == expected


@pytest.mark.parametrize(
    ("money", "folio", "entry", "agent", "expected"),
    [
        # Ledger A, T12151, T11343, T4208 and T11947: marked in entry, folio, by the account
        (
            ["140", "0", "0"],
            [""] * 3,
            "7 pounds Tobacco 140 [pounds tobacco]",
            "S",
            True,
        ),
        (["9005", "", ""], ["9005 [pounds tobacco]", "", ""], "[Total]", None, True),
        ([""] * 3, ["620", "", ""], "To 1 Transfer Note", "Tobacco", True),
        (["1079", "", ""], [""] * 3, "By 1 Hogshead", "Tobacco", True),
        # Ledger A, T2919 and T3190: money beside or for a weight
        (["12", "9", "2"], ["12", "9", "2"], "To  4000 [pounds tobacco]", "N", False),
        (
            ["2", "2", "10"],
            ["2", "2", "10"],
            "By 252 pounds Tobacco @ 17/",
            None,
            False,
        ),
        (["70", "", ""], [""] * 3, "To a Negro named Fortune", None, False),
    ],
)
def test_weight_of_tobacco_is_no_money(
    money: list[str], folio: list[str], entry: str, agent: str | None, expected: bool
) -> None:
    config = csvToRDF.load_config(HERE / "gwfp" / "csvToRDF_config__Ledger_A.json")
    assert csvToRDF.is_weight(money, folio, entry, agent, config) is expected


@pytest.mark.parametrize(
    ("entry", "side", "expected"),
    [
        ("To Cash per receipt", "Left", "debit"),
        ("By knitting a pair of yarn Gloves", "Right", "credit"),
        ("To Cash", "Right", None),
        ("Lots in Coxburgh", "Left", None),
    ],
)
def test_direction_from_wording_and_side(
    entry: str, side: str, expected: str | None
) -> None:
    assert csvToRDF._worded_direction(entry, side) == expected


def test_direction_depends_on_the_kind_of_account(tmp_path: Path) -> None:
    """Three rows of Washington's ledgers: money lent, money paid from and into the cash account."""
    (tmp_path / "t.csv").write_text(
        "BK_DEBIT_CREDIT,BK_WHEN,BK_ECONOMIC_UNIT,BK_MONEY,BK_ENTRY\n"
        'Debit,25 August 1750,"Washington, Lawrence",1,To Cash lent you in Frederick\n'
        "Credit,17 December 1773,Cash,2,By Cash paid Mrs Margaret Manley\n"
        "Debit,21 March 1772,Cash,3,To Cash of Colonel Lewis Burwell\n",
        encoding="utf-8",
    )
    settings = json.loads(
        (HERE / "gwfp" / "csvToRDF_config__Ledger_A.json").read_text("utf-8")
    )
    settings["FILENAME"] = "t.csv"
    (tmp_path / "t.json").write_text(json.dumps(settings), encoding="utf-8")
    config = csvToRDF.load_config(tmp_path / "t.json")
    graph = csvToRDF.build_graph(
        config, csvToRDF.read_table(config.csv_path), csvToRDF.Report(config="t")
    )
    parties = [
        tuple(
            str(
                graph.value(URIRef(f"{config.base_url}{config.pid}#T{n}TM"), BK[p])
            ).split("#")[-1]
            for p in ("from", "to")
        )
        for n in range(3)
    ]
    assert parties == [
        ("GeorgeWashington", "WashingtonLawrence"),
        ("GeorgeWashington", "Cash"),
        ("Cash", "GeorgeWashington"),
    ]


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("1772", "1772"),
        ("September 1790", "1790-09"),
        (" December 1771", "1771-12"),
        ("2 April 1750", "1750-04-02"),
        ("1809-01-17", "1809-01-17"),
        ("5 February", None),
        ("November", None),
        ("14.Aug", None),
        ("171 794", None),
    ],
)
def test_parse_when_keeps_source_precision(raw: str, expected: str | None) -> None:
    assert csvToRDF.parse_when(raw) == expected


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("371", 371.0),
        ("3,5", 3.5),
        ("167. 5", 167.5),
        ("1 1/2", 1.5),
        # Ledger A, T3805: the folio has 01.Feb where the transcription gives 0,5
        ("01.Feb", 0.5),
        ("03.Apr", 0.75),
        ("05.Mai", None),
        ("$4605", None),
        ("7.75, 4.25", None),
    ],
)
def test_parse_quantity(raw: str, expected: float | None) -> None:
    assert csvToRDF.parse_quantity(raw) == expected


@pytest.mark.parametrize(
    ("name", "fragment"),
    [
        ("Fairfax, George William", "FairfaxGeorgeWilliam"),
        ("Ballinger (Ballenger), Francis", "BallingerBallengerFrancis"),
        ("Ballinger (Ballenger), James", "BallingerBallengerJames"),
        ("Carlyle & Adam (firm)", "Carlyle&Adamfirm"),
    ],
)
def test_agent_fragment_keeps_names_apart(name: str, fragment: str) -> None:
    assert csvToRDF.agent_fragment(name) == fragment


def test_ledger_a_keeps_the_exchange_booked_under_tobacco() -> None:
    config = csvToRDF.load_config(HERE / "gwfp" / "csvToRDF_config__Ledger_A.json")
    # T11965 and T11966 stand in the cash account, 160 + 36 = 196 pounds
    assert config.money_rows == {"11965", "11966"}
    table = csvToRDF.read_table(config.csv_path)
    graph = csvToRDF.build_graph(config, table, csvToRDF.Report("Ledger A"))
    for name, amount in (("T11965M0", 36.0), ("To11966M0", 196.0)):
        money = next(s for s in set(graph.subjects()) if str(s).endswith("#" + name))
        assert float(graph.value(money, BK.quantity)) == amount
    assert not [s for s in graph.subjects() if str(s).endswith("#T10926M0")]
    # T4664: 730 pounds of tobacco and 351 pounds 18 shillings 1 penny of money, which are
    # the sum of the money alone on folio 49
    money = next(s for s in set(graph.subjects()) if str(s).endswith("#T4664M0"))
    assert float(graph.value(money, BK.quantity)) == 351


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q", "-p", "no:cacheprovider"]))
