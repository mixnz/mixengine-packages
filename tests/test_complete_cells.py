import contextlib
import io
import json
import sys
import tempfile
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


def incoming(kind, version, cells):
    directory = Path(tempfile.mkdtemp())
    for os_name, arch in cells:
        manifest = directory / f"{kind}-{version}-{os_name}-{arch}.tar.zst.json"
        manifest.write_text(json.dumps(
            {"kind": kind, "version": version, "os": os_name, "arch": arch}))
    return directory


def nothing_published(tag):
    return set()


def run(directory, existing=nothing_published):
    readme = Path(tempfile.mkdtemp()) / "README.md"
    readme.write_text(README, encoding="utf-8")
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = complete_cells.main([str(directory), "--readme", str(readme)], existing)
    return code, out.getvalue()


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


class Main(unittest.TestCase):
    def test_a_version_with_every_cell_passes(self):
        code, _ = run(incoming("postgres", "18.7", ALL_FIVE))
        self.assertEqual(code, 0)

    def test_a_version_missing_cells_is_refused_and_names_them(self):
        code, out = run(incoming("postgres", "18.7", [("macos", "x86_64"), ("windows", "x86_64")]))
        self.assertEqual(code, 1)
        self.assertIn("postgres-18.7 is missing linux/aarch64, linux/x86_64, macos/aarch64", out)

    def test_cells_already_on_the_release_count_as_present(self):
        published = {"postgres-18.7-linux-x86_64.tar.zst.json",
                     "postgres-18.7-linux-aarch64.tar.zst.json",
                     "postgres-18.7-macos-aarch64.tar.zst.json"}
        code, _ = run(incoming("postgres", "18.7", [("macos", "x86_64"), ("windows", "x86_64")]),
                      lambda tag: published)
        self.assertEqual(code, 0)

    def test_a_cell_the_readme_declares_empty_is_not_required(self):
        four = [cell for cell in ALL_FIVE if cell != ("windows", "x86_64")]
        code, _ = run(incoming("redis", "7.2.9", four))
        self.assertEqual(code, 0)

    def test_a_version_under_no_row_only_warns(self):
        code, out = run(incoming("postgres", "99.1", [("linux", "x86_64")]))
        self.assertEqual(code, 0)
        self.assertIn("::warning::postgres-99.1", out)


if __name__ == "__main__":
    unittest.main()
