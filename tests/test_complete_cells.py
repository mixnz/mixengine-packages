import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

import complete_cells  # noqa: E402

README = """\
## Packages

### [PostgreSQL](docs/packages/postgres.md)

| Version | macOS aarch64 | macOS x86_64 | Linux x86_64 | Linux aarch64 | Windows x86_64 | Windows aarch64 |
| --- | :---: | :---: | :---: | :---: | :---: | :---: |
| **17** | ✅ | ✅ | ✅ | ✅ | ✅ | — |
| **18** | ✅ | ✅ | ✅ | ✅ | ✅ | — |

### [Redis](docs/packages/redis-memcached.md)

| Version | macOS aarch64 | macOS x86_64 | Linux x86_64 | Linux aarch64 | Windows x86_64 | Windows aarch64 |
| --- | :---: | :---: | :---: | :---: | :---: | :---: |
| **7.2** | ✅ | ✅ | ✅ | ✅ | — | — |
| **7.4** | ✅ | ✅ | ✅ | ✅ | ✅ | — |

## The rules every row above answers to
"""

ALL_FIVE = [("macos", "aarch64"), ("macos", "x86_64"), ("linux", "x86_64"), ("linux", "aarch64"),
            ("windows", "x86_64")]


def assets(kind, version, cells):
    return {f"{kind}-{version}-{os_name}-{arch}.{'zip' if os_name == 'windows' else 'tar.zst'}{ext}"
            for os_name, arch in cells for ext in ("", ".json")}


class Contract(unittest.TestCase):
    def test_ticks_are_cells_and_dashes_are_not(self):
        rules = complete_cells.contract(README)
        self.assertEqual(rules["postgres"][(18,)], set(ALL_FIVE))
        self.assertNotIn(("windows", "x86_64"), rules["redis"][(7, 2)])
        self.assertIn(("windows", "x86_64"), rules["redis"][(7, 4)])

    def test_a_version_falls_under_the_longest_row_that_prefixes_it(self):
        rules = complete_cells.contract(README)["redis"]
        self.assertEqual(complete_cells.promised(rules, "7.2.9"), rules[(7, 2)])
        self.assertEqual(complete_cells.promised(rules, "7.4.1"), rules[(7, 4)])
        self.assertIsNone(complete_cells.promised(rules, "7.20.0"))


class Audit(unittest.TestCase):
    rules = complete_cells.contract(README)

    def test_a_release_with_every_cell_is_not_reported(self):
        releases = {"postgres-18.7": assets("postgres", "18.7", ALL_FIVE)}
        self.assertEqual(complete_cells.audit(releases, self.rules), {})

    def test_a_release_short_of_cells_is_reported_with_exactly_those_cells(self):
        have = [("macos", "x86_64"), ("windows", "x86_64")]
        releases = {"postgres-18.7": assets("postgres", "18.7", have)}
        self.assertEqual(complete_cells.audit(releases, self.rules),
                         {"postgres-18.7": {("macos", "aarch64"), ("linux", "x86_64"),
                                            ("linux", "aarch64")}})

    def test_a_cell_the_readme_declares_empty_is_not_required(self):
        four = [cell for cell in ALL_FIVE if cell != ("windows", "x86_64")]
        releases = {"redis-7.2.9": assets("redis", "7.2.9", four)}
        self.assertEqual(complete_cells.audit(releases, self.rules), {})

    def test_releases_that_are_not_packages_or_fall_under_no_row_are_left_alone(self):
        releases = {"index": {"index.json"}, "postgres-99.1": set(), "meilisearch-1.5": set()}
        self.assertEqual(complete_cells.audit(releases, self.rules), {})

    def test_an_archive_without_its_manifest_does_not_count_as_a_cell(self):
        releases = {"postgres-18.7": {"postgres-18.7-linux-x86_64.tar.zst"}}
        self.assertEqual(len(complete_cells.audit(releases, self.rules)["postgres-18.7"]), 5)


class Dispatching(unittest.TestCase):
    def test_a_version_never_built_by_a_release_run_is_dispatched(self):
        self.assertTrue(complete_cells.should_dispatch(None)[0])

    def test_a_failed_or_cancelled_last_build_is_dispatched_again(self):
        self.assertTrue(complete_cells.should_dispatch(("completed", "failure"))[0])
        self.assertTrue(complete_cells.should_dispatch(("completed", "cancelled"))[0])

    def test_a_build_that_succeeded_and_left_the_cell_empty_is_not_run_again(self):
        wanted, reason = complete_cells.should_dispatch(("completed", "success"))
        self.assertFalse(wanted)
        self.assertIn("publisher has nothing", reason)

    def test_a_build_still_running_is_left_to_finish(self):
        self.assertFalse(complete_cells.should_dispatch(("in_progress", ""))[0])

    def test_the_version_input_is_named_the_way_each_workflow_names_it(self):
        self.assertEqual(complete_cells.VERSION_INPUT.get("postgres"), "versions")
        self.assertEqual(complete_cells.VERSION_INPUT.get("php"), "branch")
        self.assertNotIn("node", complete_cells.VERSION_INPUT)


if __name__ == "__main__":
    unittest.main()
