import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from repository_audit import data_rules
from build_bibliometric_metrics import extract_record_id


EXPECTED_SOURCE_SNAPSHOTS = {
    "google_scholar": (30, "99809df1"),
    "scopus": (24, "94b54634"),
    "web_of_science": (23, "647e7ea2"),
    "orcid": (29, "cdc9a3d6"),
}

# Only the reviewed mappings participate in the historical signatures.
FROZEN_RECORD_IDS = {
    "google_scholar": {
        "eJNKcHsAAAAJ:2osOgNQ5qMEC",
        "eJNKcHsAAAAJ:3fE2CSJIrl8C",
        "eJNKcHsAAAAJ:4TOpqqG69KYC",
        "eJNKcHsAAAAJ:5nxA0vEk-isC",
        "eJNKcHsAAAAJ:7PzlFSSx8tAC",
        "eJNKcHsAAAAJ:8k81kl-MbHgC",
        "eJNKcHsAAAAJ:9yKSN-GCB0IC",
        "eJNKcHsAAAAJ:HDshCWvjkbEC",
        "eJNKcHsAAAAJ:M3ejUd6NZC8C",
        "eJNKcHsAAAAJ:MXK_kJrjxJIC",
        "eJNKcHsAAAAJ:QIV2ME_5wuYC",
        "eJNKcHsAAAAJ:R3hNpaxXUhUC",
        "eJNKcHsAAAAJ:Se3iqnhoufwC",
        "eJNKcHsAAAAJ:UebtZRa9Y70C",
        "eJNKcHsAAAAJ:W7OEmFMy1HYC",
        "eJNKcHsAAAAJ:Wp0gIr-vW9MC",
        "eJNKcHsAAAAJ:YOwf2qJgpHMC",
        "eJNKcHsAAAAJ:YsMSGLbcyi4C",
        "eJNKcHsAAAAJ:ZeXyd9-uunAC",
        "eJNKcHsAAAAJ:Zph67rFs4hoC",
        "eJNKcHsAAAAJ:_FxGoFyzp5QC",
        "eJNKcHsAAAAJ:aqlVkmm33-oC",
        "eJNKcHsAAAAJ:d1gkVwhDpl0C",
        "eJNKcHsAAAAJ:eQOLeE2rZwMC",
        "eJNKcHsAAAAJ:qUcmZB5y_30C",
        "eJNKcHsAAAAJ:qjMakFHDy7sC",
        "eJNKcHsAAAAJ:qxL8FJ1GzNcC",
        "eJNKcHsAAAAJ:roLk4NBRz8UC",
        "eJNKcHsAAAAJ:u-x6o8ySG0sC",
        "eJNKcHsAAAAJ:zYLM7Y9cAGgC",
    },
    "scopus": {
        "105024199202",
        "105025783242",
        "105029115097",
        "105051391409",
        "105054550228",
        "85071667621",
        "85073253514",
        "85090047441",
        "85095700543",
        "85099892397",
        "85104263465",
        "85117190747",
        "85117372664",
        "85122793528",
        "85135566113",
        "85138658502",
        "85139307465",
        "85152360293",
        "85160444099",
        "85187690139",
        "85188537023",
        "85207560508",
        "85208483551",
        "85213532603",
    },
    "web_of_science": {
        "doi:10.1002/csc2.20488",
        "doi:10.1002/csc2.20816",
        "doi:10.1007/s00122-026-05387-3",
        "doi:10.1007/s10681-019-2499-x",
        "doi:10.1007/s10681-022-03077-x",
        "doi:10.1016/j.csbj.2022.09.029",
        "doi:10.1016/j.livsci.2024.105433",
        "doi:10.1016/j.sajb.2024.10.052",
        "doi:10.1111/pbr.12972",
        "doi:10.1111/pbr.12973",
        "doi:10.1371/journal.pone.0245298",
        "doi:10.1590/1678-992x-2022-0233",
        "doi:10.1590/1678-992x-2025-0020",
        "doi:10.1590/1984-70332020v20n4a55",
        "doi:10.1590/1984-70332021v21n3a41",
        "doi:10.3389/fpls.2024.1483340",
        "doi:10.3390/agriculture16202290",
        "doi:10.3390/agronomy13030937",
        "doi:10.3390/agronomy13051261",
        "doi:10.3390/agronomy14102234",
        "doi:10.37496/rbz5320240001",
        "doi:10.4238/gmr18332",
        "doi:10.4238/gmr18434",
    },
    "orcid": {
        "doi:10.1002/csc2.20488",
        "doi:10.1002/csc2.20816",
        "doi:10.1007/s00122-026-05387-3",
        "doi:10.1007/s10681-019-2499-x",
        "doi:10.1007/s10681-022-03077-x",
        "doi:10.1016/j.csbj.2022.09.029",
        "doi:10.1016/j.livsci.2024.105433",
        "doi:10.1016/j.sajb.2024.10.052",
        "doi:10.1101/2024.01.31.578252",
        "doi:10.1111/pbr.12972",
        "doi:10.1111/pbr.12973",
        "doi:10.1371/journal.pone.0245298",
        "doi:10.1590/1678-992x-2022-0233",
        "doi:10.1590/1678-992x-2025-0020",
        "doi:10.1590/1984-70332020v20n4a55",
        "doi:10.1590/1984-70332021v21n3a41",
        "doi:10.31421/ijhs/31/2025/15419",
        "doi:10.33158/asb.r145.v8.2022",
        "doi:10.33158/asb.r179.v9.2023",
        "doi:10.3389/fpls.2024.1483340",
        "doi:10.3390/agriculture16202290",
        "doi:10.3390/agronomy13030937",
        "doi:10.3390/agronomy13051261",
        "doi:10.3390/agronomy14102234",
        "doi:10.3390/ijpb16040124",
        "doi:10.3390/ijpb17010006",
        "doi:10.37496/rbz5320240001",
        "doi:10.4238/gmr18332",
        "doi:10.4238/gmr18434",
    },
}

SCHOLAR_DUPLICATE_PUBLICATION_ID = (
    "journal-2021-genome-enabled-prediction-trait-complexity"
)
SCHOLAR_PRIMARY_RECORD_ID = "eJNKcHsAAAAJ:qjMakFHDy7sC"
SCHOLAR_ALIAS_RECORD_ID = "eJNKcHsAAAAJ:Se3iqnhoufwC"


def fnv1a_32(value: str) -> str:
    hash_value = 0x811C9DC5
    for byte in value.encode("utf-8"):
        hash_value ^= byte
        hash_value = (hash_value * 0x01000193) & 0xFFFFFFFF
    return f"{hash_value:08x}"


def source_snapshot_signature(links: list[dict]) -> str:
    rows = sorted(
        "|".join(
            (
                link["record_id"],
                link["publication_id"],
                link["role"],
                link.get("primary_record_id", ""),
                link["match_basis"],
            )
        )
        for link in links
    )
    return fnv1a_32("\n".join(rows))


class TestFrozenBibliographicSourceLinks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.payload = json.loads(
            (ROOT / "bibliographic-source-links.json").read_text(
                encoding="utf-8"
            )
        )

    def test_source_mapping_snapshot_counts_and_signatures_are_frozen(self):
        sources = self.payload["sources"]
        self.assertEqual(set(sources), set(EXPECTED_SOURCE_SNAPSHOTS))
        for source, (expected_count, expected_signature) in (
            EXPECTED_SOURCE_SNAPSHOTS.items()
        ):
            with self.subTest(source=source):
                links = sources[source]["links"]
                self.assertEqual(len({row["record_id"] for row in links}), len(links))
                links = [
                    row for row in links
                    if row["record_id"] in FROZEN_RECORD_IDS[source]
                ]
                self.assertEqual(len(links), expected_count)
                self.assertEqual(
                    source_snapshot_signature(links),
                    expected_signature,
                )

    def test_scholar_duplicate_is_explicit_primary_alias_pair(self):
        links = [
            link
            for link in self.payload["sources"]["google_scholar"]["links"]
            if link["publication_id"] == SCHOLAR_DUPLICATE_PUBLICATION_ID
        ]
        self.assertGreaterEqual(len(links), 2)

        by_id = {link["record_id"]: link for link in links}
        for record_id, link in by_id.items():
            if record_id != SCHOLAR_PRIMARY_RECORD_ID:
                self.assertEqual(link["role"], "alias")
                self.assertEqual(link["primary_record_id"], SCHOLAR_PRIMARY_RECORD_ID)
        self.assertEqual(by_id[SCHOLAR_PRIMARY_RECORD_ID]["role"], "primary")
        self.assertEqual(
            by_id[SCHOLAR_PRIMARY_RECORD_ID]["match_basis"],
            "normalized_title",
        )
        self.assertEqual(by_id[SCHOLAR_ALIAS_RECORD_ID]["role"], "alias")
        self.assertEqual(
            by_id[SCHOLAR_ALIAS_RECORD_ID]["primary_record_id"],
            SCHOLAR_PRIMARY_RECORD_ID,
        )
        self.assertEqual(
            by_id[SCHOLAR_ALIAS_RECORD_ID]["match_basis"],
            "manual_duplicate_reconciliation",
        )

    def test_new_links_require_matching_canonical_evidence(self):
        registry = json.loads((ROOT / "academic-registry.json").read_text(encoding="utf-8"))
        works = {work["id"]: work for work in registry["works"]}
        fallback = json.loads((ROOT / "fallback-data.json").read_text(encoding="utf-8"))
        for source, definition in self.payload["sources"].items():
            articles = fallback["academicData"].get(source, {}).get("articles", [])
            index = {extract_record_id(source, article): article for article in articles}
            for link in definition["links"]:
                rid = link["record_id"]
                if rid in FROZEN_RECORD_IDS[source]:
                    continue
                work = works[link["publication_id"]]
                if source == "scopus":
                    # The public summary deliberately contains no document rows.
                    self.assertTrue(work.get("source_presence", {}).get(source))
                    continue
                if source in {"orcid", "web_of_science"}:
                    self.assertEqual(rid, "doi:" + data_rules.normalize_doi(work["doi"]))
                elif fallback["sourceStates"][source]["status"] != "unavailable":
                    article = index[rid]
                    self.assertEqual(data_rules.normalize_title(article["title"]),
                                     data_rules.normalize_title(work["title"]))
                    if article.get("year") and work.get("year"):
                        self.assertEqual(str(article["year"]), str(work["year"]))
                    if article.get("doi") and work.get("doi"):
                        self.assertEqual(data_rules.normalize_doi(article["doi"]),
                                         data_rules.normalize_doi(work["doi"]))

    def test_frozen_links_resolve_the_known_scholar_duplicate(self):
        violations = data_rules.audit_academic_data(ROOT)
        self.assertFalse(
            [
                violation
                for violation in violations
                if violation.rule_id
                == "BIBLIOGRAPHIC_SOURCE_LINKS_STRUCTURE"
            ],
            violations,
        )
        self.assertFalse(
            [
                violation
                for violation in violations
                if violation.rule_id
                == "BIBLIOMETRIC_SOURCE_DUPLICATE_TITLE"
            ],
            violations,
        )


if __name__ == "__main__":
    unittest.main()
