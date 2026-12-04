# mixengine-packages

Runtime and service artifacts for [MixEngine](https://github.com/mixnz/mixlab), and the
signed index that tells a MixEngine daemon what exists and where to get it.

This repository holds **no MixEngine source code**. It exists because the two things release on
different clocks: a PHP security release has to reach users the day it lands, and waiting for a
MixEngine release to carry it would make MixEngine's release cadence a function of every upstream
project it packages. Its release assets are also a permanent archive — the index promises that a
blueprint pinning PHP 8.1.29 keeps working forever, and upstreams prune, so the index must never
point at an upstream URL.

## What is here

```
schema/       the index and artifact formats, as JSON Schema, versioned
data/         upstream end-of-life dates, so the index can carry them; the extension roster; and
              watch-ignore.json, the versions the daily watcher has been told to leave alone for now
tools/        the recipes themselves, plus index generation and verification — Python 3, stdlib
              only for anything that runs on a build machine; `verify.py` alone pulls in
              `jsonschema`
.github/      the workflows that run the recipes on GitHub runners
docs/         one page per package under `packages/`, the rules they all answer to beside it,
              `roadmap.md` — what is left — and `roadmap-history.md`, which is what every closed
              task settled
```

Nothing here is built on a developer's machine on purpose. There is no macOS or Linux in this
project's hands, and an artifact built on a machine nobody else can reproduce is an artifact nobody
can audit. The runners are the build machines.

## What is packaged, and where it runs

One table per package. The six columns are the six cells MixEngine runs on; a row is a **version
line**, and every patch release ever published on that line stays in the index — see
[the archive](docs/the-archive.md) for why that is a promise rather than a habit.

**A table shows at most the fifteen newest lines of its package**, one row per line and never one
per patch: PHP 8.5.2 being published is what the **8.5** row means, and 8.5.1 has no row of its own.
The cap is on this page and nowhere else — a line that falls off the bottom of its table is still in
the index, still installable, and still listed on its package's page, which is where the full list
lives.

| Mark | Means |
| :---: | --- |
| ✅ | an archive for that cell is in the published, signed index today |
| — | no artifact is offered there, for the reason on that package's page |

**No cell below is a recipe waiting to be run.** There used to be a third mark for that — a kind
whose recipe was finished and whose releases page held nothing — and
[P12](docs/roadmap-history.md) was the task of running the four builds it stood for. It is closed,
and the mark is gone with it: every cell here is either an archive or a stated absence.

The ✅ marks are what the index actually contains for the lines shown; the — marks are what the
recipe that would produce the cell says about it. Where the two could disagree, the index wins and this table is wrong —
`tools/permanence.py` is what re-reads the index, and each package's page is what explains the shape.

### [PHP](docs/packages/php.md)

| Version | macOS aarch64 | macOS x86_64 | Linux x86_64 | Linux aarch64 | Windows x86_64 | Windows aarch64 |
| --- | :---: | :---: | :---: | :---: | :---: | :---: |
| **7.0** | ✅ | ✅ | ✅ | ✅ | ✅ | — |
| **7.1** | ✅ | ✅ | ✅ | ✅ | ✅ | — |
| **7.2** | ✅ | ✅ | ✅ | ✅ | ✅ | — |
| **7.3** | ✅ | ✅ | ✅ | ✅ | ✅ | — |
| **7.4** | ✅ | ✅ | ✅ | ✅ | ✅ | — |
| **8.0** | ✅ | ✅ | ✅ | ✅ | ✅ | — |
| **8.1** | ✅ | ✅ | ✅ | ✅ | ✅ | — |
| **8.2** | ✅ | ✅ | ✅ | ✅ | ✅ | — |
| **8.3** | ✅ | ✅ | ✅ | ✅ | ✅ | — |
| **8.4** | ✅ | ✅ | ✅ | ✅ | ✅ | — |
| **8.5** | ✅ | ✅ | ✅ | ✅ | ✅ | — |

Three recipes reach those five cells, and the Windows one is a borrow — so there is no
Windows-on-ARM column, upstream publishing no ARM64 Windows PHP to borrow.

### [Node.js](docs/packages/node.md)

| Version | macOS aarch64 | macOS x86_64 | Linux x86_64 | Linux aarch64 | Windows x86_64 | Windows aarch64 |
| --- | :---: | :---: | :---: | :---: | :---: | :---: |
| **16** | ✅ | ✅ | ✅ | ✅ | ✅ | — |
| **18** | ✅ | ✅ | ✅ | ✅ | ✅ | — |
| **20** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| **22** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| **24** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| **26** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |

Even lines only — an odd line is a Current release that never becomes LTS and ends within months.
The floor is 16 because that is where a *native* build exists for every cell, and Windows on ARM
starts at 20.0.0 because that is upstream's first build for it.

### [Python](docs/packages/python.md)

| Version | macOS aarch64 | macOS x86_64 | Linux x86_64 | Linux aarch64 | Windows x86_64 | Windows aarch64 |
| --- | :---: | :---: | :---: | :---: | :---: | :---: |
| **3.10** | ✅ | ✅ | ✅ | ✅ | ✅ | — |
| **3.11** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| **3.12** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| **3.13** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| **3.14** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| **3.15** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |

The 3.10 line has no ARM64 Windows build in `python-build-standalone`, which is the whole of that
absence.

### [Ruby](docs/packages/ruby.md)

| Version | macOS aarch64 | macOS x86_64 | Linux x86_64 | Linux aarch64 | Windows x86_64 | Windows aarch64 |
| --- | :---: | :---: | :---: | :---: | :---: | :---: |
| **3.2** | ✅ | ✅ | ✅ | ✅ | ✅ | — |
| **3.3** | ✅ | ✅ | ✅ | ✅ | ✅ | — |
| **3.4** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| **4.0** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |

Windows borrows RubyInstaller, whose first ARM64 archive is in the 3.4 line; the four Unix cells are
compiled here, because no publisher offers a relocatable Ruby for them.

### [Go](docs/packages/go.md)

| Version | macOS aarch64 | macOS x86_64 | Linux x86_64 | Linux aarch64 | Windows x86_64 | Windows aarch64 |
| --- | :---: | :---: | :---: | :---: | :---: | :---: |
| **1.21** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| **1.22** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| **1.23** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| **1.24** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| **1.25** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| **1.26** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| **1.27** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |

Every cell borrowed from go.dev and none empty. The floor is 1.21 because that is where a Go release
became a three-part version and the `go` command learned `GOTOOLCHAIN`, which MixEngine sets to
`local` so a pinned version stays the one that builds.

### [Java](docs/packages/java.md)

| Version | macOS aarch64 | macOS x86_64 | Linux x86_64 | Linux aarch64 | Windows x86_64 | Windows aarch64 |
| --- | :---: | :---: | :---: | :---: | :---: | :---: |
| **11** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| **17** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| **21** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| **25** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |

LTS lines only, every cell Microsoft Build of OpenJDK — the one publisher with a Windows ARM64 JDK on
all four, where Temurin has it on 21 alone. The Linux cells name the system libraries they load
(`libz`, `freetype`, X11, ALSA) in `requires.libraries` rather than carrying them.

### [Composer](docs/packages/composer.md)

| Version | macOS aarch64 | macOS x86_64 | Linux x86_64 | Linux aarch64 | Windows x86_64 | Windows aarch64 |
| --- | :---: | :---: | :---: | :---: | :---: | :---: |
| **2.2** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| **2.10** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| **2.11** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |

One file for every cell — `composer.phar`, run by whichever PHP MixEngine resolves — packed six
times because the index has no cell for a file that runs everywhere; the page says why that is
cheaper than a schema change.

### [MSYS2](docs/packages/msys2.md)

| Version | macOS aarch64 | macOS x86_64 | Linux x86_64 | Linux aarch64 | Windows x86_64 | Windows aarch64 |
| --- | :---: | :---: | :---: | :---: | :---: | :---: |
| **2026.10.08** | — | — | — | — | ✅ | ✅ |

The compiler a Windows Ruby lacks: MSYS2 with the toolchain `ridk install 3` would add, UCRT gcc on
x86_64 and clang on ARM64, built here and versioned by its build date. MixEngine installs it as a
toolchain and points every Ruby at it through `MSYS2_PATH`; Windows only, as RubyInstaller is.

### [Caddy](docs/packages/caddy.md)

| Version | macOS aarch64 | macOS x86_64 | Linux x86_64 | Linux aarch64 | Windows x86_64 | Windows aarch64 |
| --- | :---: | :---: | :---: | :---: | :---: | :---: |
| **2.7** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| **2.8** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| **2.9** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| **2.10** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| **2.11** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |

The recipe takes any 2.x and states no floors of its own — which cells a release built is read off
that release's own asset list. For the record: below 2.4.0 there is no macOS ARM build and below
2.4.5 no Windows ARM one.

### [MariaDB](docs/packages/mariadb.md)

| Version | macOS aarch64 | macOS x86_64 | Linux x86_64 | Linux aarch64 | Windows x86_64 | Windows aarch64 |
| --- | :---: | :---: | :---: | :---: | :---: | :---: |
| **10.6** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| **10.11** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| **11.4** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| **11.8** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| **12.3** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |

Six full cells that upstream does not have: it publishes x86_64 for Linux and Windows and nothing
else, so three recipes stand behind this row and three of the cells are compiled here.

### [MySQL](docs/packages/mysql.md)

| Version | macOS aarch64 | macOS x86_64 | Linux x86_64 | Linux aarch64 | Windows x86_64 | Windows aarch64 |
| --- | :---: | :---: | :---: | :---: | :---: | :---: |
| **5.6** | ✅ | ✅ | ✅ | ✅ | ✅ | — |
| **5.7** | ✅ | ✅ | ✅ | ✅ | ✅ | — |
| **8.0** | ✅ | ✅ | ✅ | ✅ | ✅ | — |
| **8.4** | ✅ | ✅ | ✅ | ✅ | ✅ | — |
| **9.7** | ✅ | ✅ | ✅ | ✅ | ✅ | — |

Twenty-five cells, and eight of them are compiled here because upstream **withdrew macOS from 5.6
and 5.7 while both lines were still alive**: 5.7.31 offers a `macos10.14-x86_64` tarball and 5.7.44,
the last release of that line, offers no macOS asset of any kind. The two Linux cells of those lines
are compiled rather than half-borrowed, since the ARM one has nothing to borrow and two Linux
artifacts of one version — one Oracle's 2021 build at a glibc floor of 2.12, one built here in 2026
against an OpenSSL this repository supplies — would be two different databases under one version
number. Windows on ARM is empty on every line: Oracle has never published one, at any version.

### [MongoDB](docs/packages/mongodb.md)

| Version | macOS aarch64 | macOS x86_64 | Linux x86_64 | Linux aarch64 | Windows x86_64 | Windows aarch64 |
| --- | :---: | :---: | :---: | :---: | :---: | :---: |
| **6.0** | ✅ | ✅ | ✅ | ✅ | ✅ | — |
| **7.0** | ✅ | ✅ | ✅ | ✅ | ✅ | — |
| **8.0** | ✅ | ✅ | ✅ | ✅ | ✅ | — |
| **8.2** | ✅ | ✅ | ✅ | ✅ | ✅ | — |
| **8.3** | ✅ | ✅ | ✅ | ✅ | ✅ | — |
| **9.0** | ✅ | ✅ | ✅ | ✅ | ✅ | — |

Every cell borrowed, and Windows on ARM is upstream's own absence: no MongoDB has ever been built
for it, at any version. The floor is 6.0 because that is where a line stops being whole — upstream
withdrew macOS from 5.0 and 4.4 *while it was still patching them*, so the newest patch of either
has no macOS build at all. **Thirty cells and no shell in any of them:** the server archive
stopped carrying one at 6.0, so the shell is the row below.

### [mongosh](docs/packages/mongodb.md#the-shell-is-a-different-package)

| Version | macOS aarch64 | macOS x86_64 | Linux x86_64 | Linux aarch64 | Windows x86_64 | Windows aarch64 |
| --- | :---: | :---: | :---: | :---: | :---: | :---: |
| **2.11** | ✅ | ✅ | ✅ | ✅ | ✅ | — |
| **2.12** | ✅ | ✅ | ✅ | ✅ | ✅ | — |
| **2.13** | ✅ | ✅ | ✅ | ✅ | ✅ | — |
| **2.14** | ✅ | ✅ | ✅ | ✅ | ✅ | — |

Its own kind rather than a directory inside the server's, because it is its own release train under
its own licence — **Apache-2.0** against the server's SSPL v1 — and two products under one version
number could not answer whose version it was. The absent cell is upstream's, the same one and for
the same reason. It **asks less of a machine than the server does** — glibc 2.27 against 2.34, and
no AVX — so a daemon installing the pair reads each artifact's `requires` rather than the row's.

### [PostgreSQL](docs/packages/postgres.md)

| Version | macOS aarch64 | macOS x86_64 | Linux x86_64 | Linux aarch64 | Windows x86_64 | Windows aarch64 |
| --- | :---: | :---: | :---: | :---: | :---: | :---: |
| **14** | ✅ | ✅ | ✅ | ✅ | ✅ | — |
| **15** | ✅ | ✅ | ✅ | ✅ | ✅ | — |
| **16** | ✅ | ✅ | ✅ | ✅ | ✅ | — |
| **17** | ✅ | ✅ | ✅ | ✅ | ✅ | — |
| **18** | ✅ | ✅ | ✅ | ✅ | ✅ | — |
| **19** | ✅ | ✅ | ✅ | ✅ | ✅ | — |

Windows on ARM is upstream's answer rather than this repository's: PostgreSQL does not compile there
on any version offered here, and the cell opens when 19 ships.

### [Redis](docs/packages/redis-memcached.md)

| Version | macOS aarch64 | macOS x86_64 | Linux x86_64 | Linux aarch64 | Windows x86_64 | Windows aarch64 |
| --- | :---: | :---: | :---: | :---: | :---: | :---: |
| **7.2** | ✅ | ✅ | ✅ | ✅ | — | — |
| **7.4** | ✅ | ✅ | ✅ | ✅ | ✅ | — |
| **8.0** | ✅ | ✅ | ✅ | ✅ | ✅ | — |
| **8.2** | ✅ | ✅ | ✅ | ✅ | ✅ | — |
| **8.4** | ✅ | ✅ | ✅ | ✅ | ✅ | — |
| **8.6** | ✅ | ✅ | ✅ | ✅ | ✅ | — |
| **8.8** | ✅ | ✅ | ✅ | ✅ | ✅ | — |
| **8.10** | ✅ | ✅ | ✅ | ✅ | ✅ | — |
| **8.12** | ✅ | ✅ | ✅ | ✅ | ✅ | — |

The floor is 7.2 because that is the oldest line upstream still patches *and* the last one under a
BSD licence. Windows x86_64 is the same source compiled against Cygwin rather than ported, with
`cygwin1.dll` beside the binaries under LGPLv3; the ARM cell is empty because there is no Cygwin
for it and an aarch64 archive may not hold x86_64 binaries.

**7.2 is the one empty cell in this table that is a version rather than an architecture.** It
compiles under Cygwin and then faults in its own startup — an access violation between `time()` and
the version banner, traced on the runner — while the same code runs in 7.4. Neither patching the
source nor building that one line at a different optimisation level is something this repository
will do, so Windows starts at 7.4 and 7.2 ships the four cells it can.

### [Valkey](docs/packages/valkey.md)

| Version | macOS aarch64 | macOS x86_64 | Linux x86_64 | Linux aarch64 | Windows x86_64 | Windows aarch64 |
| --- | :---: | :---: | :---: | :---: | :---: | :---: |
| **7.2** | ✅ | ✅ | ✅ | ✅ | — | — |
| **8.0** | ✅ | ✅ | ✅ | ✅ | ✅ | — |
| **8.1** | ✅ | ✅ | ✅ | ✅ | ✅ | — |
| **9.0** | ✅ | ✅ | ✅ | ✅ | ✅ | — |
| **9.1** | ✅ | ✅ | ✅ | ✅ | ✅ | — |
| **9.2** | ✅ | ✅ | ✅ | ✅ | ✅ | — |

The Redis row's BSD continuation: Valkey forked from Redis 7.2.4 and is BSD-3-Clause on every line,
built here the way Redis is. The two empty Windows columns are Redis's too — no Cygwin for ARM64, and
7.2 faulting in its own startup under Cygwin, because Valkey 7.2 is that code.

### [Memcached](docs/packages/redis-memcached.md)

| Version | macOS aarch64 | macOS x86_64 | Linux x86_64 | Linux aarch64 | Windows x86_64 | Windows aarch64 |
| --- | :---: | :---: | :---: | :---: | :---: | :---: |
| **1.6** | ✅ | ✅ | ✅ | ✅ | ✅ | — |

One line, because 1.6 is the only one upstream still tags. Windows x86_64 is **not** the same empty
cell as Redis's, and the reason once given for it — a privilege-dropping source file per Unix and
none for Windows — was a correct reading of the source tree and a wrong conclusion: those files are
optional and the build completes without them. Upstream has no native Win32 build system, so the
cell is compiled under Cygwin on the same configure line with nothing patched, and `cygwin1.dll`
(LGPLv3) travels beside the binary. Windows aarch64 stays empty because Cygwin has no aarch64 port.

### [nginx](docs/packages/nginx.md)

| Version | macOS aarch64 | macOS x86_64 | Linux x86_64 | Linux aarch64 | Windows x86_64 | Windows aarch64 |
| --- | :---: | :---: | :---: | :---: | :---: | :---: |
| **1.26** | ✅ | ✅ | ✅ | ✅ | ✅ | — |
| **1.27** | ✅ | ✅ | ✅ | ✅ | ✅ | — |
| **1.28** | ✅ | ✅ | ✅ | ✅ | ✅ | — |
| **1.29** | ✅ | ✅ | ✅ | ✅ | ✅ | — |
| **1.30** | ✅ | ✅ | ✅ | ✅ | ✅ | — |
| **1.31** | ✅ | ✅ | ✅ | ✅ | ✅ | — |

Upstream's only Windows build is a 32-bit x86 one, which runs natively under WOW64 and is what the
x86_64 cell borrows. Putting it in an archive whose manifest says `aarch64` would be a lie in the
index, so that cell is empty.

### [Apache httpd](docs/packages/httpd.md)

| Version | macOS aarch64 | macOS x86_64 | Linux x86_64 | Linux aarch64 | Windows x86_64 | Windows aarch64 |
| --- | :---: | :---: | :---: | :---: | :---: | :---: |
| **2.4** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |

The row that reads `.htaccess`, which neither nginx nor Caddy does. Every cell is compiled: the ASF
publishes source only, and the Windows build everybody uses states its digests by mail on request
and rebuilds one version number into several programs. Twenty modules, the same twenty everywhere,
and PHP is reached through `mod_proxy_fcgi` rather than a `mod_php` no PHP row here can supply.

## The rules every row above answers to

- **[Borrow before you build](docs/borrow-before-you-build.md)** — an artifact is repacked from a
  publisher who already produces something relocatable, or it is compiled here; borrowing costs one
  evaluation and building costs a pipeline kept current for every security release.
- **[One version means one thing, and no more than is needed](docs/one-version-means-one-thing.md)**
  — the cells of a version have to be the same software, and none of them ships anything a running
  process does not read. Both halves are checked by diffing finished artifacts, because intent is
  not evidence.
- **[Repack, do not rearrange](docs/repack-do-not-rearrange.md)** — a borrowed tree keeps its
  publisher's layout, and `mixengine-artifact.json` is what says where things are. An archive
  without one is not an artifact.

## The rest of it

- **[Adding a version](docs/adding-a-version.md)** — every recipe's command line, and which workflow
  runs it.
- **[A new patch arrives by itself](release/README.md#something-tells-you-a-new-version-exists)** —
  `watch-upstream.yml` asks upstream every morning, builds every patch of a packaged line published
  since the watch began by exact version, publishes the index, and says in one `upstream-watch`
  issue what it could not do. A new *line* is still a person's decision, but the watcher builds
  its newest version once **without a release** and says under it which legs built, so the
  decision starts from what the recipes can already do. A version that fails for a reason only
  upstream can fix is set aside in `data/watch-ignore.json` — with the reason and an `until`
  date, after which it is tried again — so the issue can close without the version being forgotten.
- **[Dates are the one claim here that is not about bytes](docs/end-of-life-dates.md)** — why
  `data/eol.json` is transcribed from six publishers and checked on a clock.
- **[Nothing that has been published may be deleted](docs/the-archive.md)** — what the permanence
  promise costs, what GitHub can and cannot enforce, and the signing key.
- **[Building from source](docs/building-from-source.md)** — ten rounds of CI on PHP's legacy rows,
  and almost none of it about PHP. Read it before opening any **built** cell.
- **[Roadmap](docs/roadmap.md)** — where the pipeline stands, and what is left: a PostgreSQL cell
  waiting on an upstream release, and MongoDB, which is evaluated and not yet packed.
- **[What each task settled](docs/roadmap-history.md)** — the thirty-eight that are closed, kept whole
  and in the order they were written, because what a task found outlasts the fact that it is done.

## Licences

The tooling here is MIT. **The artifacts are not ours** and each keeps its own licence: PHP under the
PHP License, and whatever `static-php-cli` links in under the terms of those projects. A borrowed
artifact is redistributed unmodified apart from the added manifest; `LICENSES.md` in each release
records what is inside it.
