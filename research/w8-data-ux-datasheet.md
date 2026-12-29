# W8 — Data model, comparison UX, datasheet, KDE

Worker W8 (data model / comparison UX / datasheet / KDE) for
https://github.com/ffangelini/particle-size-distribution-app/issues/2

Date: 2026-12-29. Builds on main-branch synthesis
`research/particle-size-distribution-app.md` §7 (statistics) and its annexes
`w3-blood-language.md` (Blood audit) and `w4-statistics-coffee.md` (W4).
Labels: **VERIFIED** = run or read in the pinned repo this session;
**[proposed]** = our design decision, not a standard and not yet built;
**unverified** = claimed nowhere reliable, needs a spike. User requirements
honoured literally: everything in a database; the user selects runs and
compares distributions; the *only* metadata the user is ever asked for is
grinder name, grinder setting, coffee name/type, processing, and a
frozen-vs-room-temperature flag. Tray/scale/calibration/cutoff below are
system-captured technical fields (defaults + flags), not extra prompts.

> **Scope update (user, incorporated this session): the POC is FILTER /
> COARSER grinds only — not espresso.** Datasheet defaults target filter
> ranges (main peak indicatively ~500–1200 µm; cf. W4's secondary brew-range
> compilations: pour-over/filter ~400–1000 µm, French press ~690–1400 µm,
> synthesis §7.4 — indicative orientation, never an acceptance limit). The
> primary scale is **1:2**; 1:1 remains available for a fines check at the
> same grind. Espresso ranges appear below only as a future-work note.
> Two consequences are flagged wherever they bite: at 1:2 the ~61 µm cutoff
> means the <100 µm fines band is only partially observed (§3.1), and
> >1000 µm is main-population tail for coarse grinds, not outliers (§3.1).
> Also: ~80% Blood + ~20% other language is explicitly allowed for accuracy
> (library choice is W9's brief, separate worker) — the storage design in
> §1.3/§2 therefore treats a Python/subprocess analysis sidecar handing
> particle rows to Blood as a legitimate co-primary path, with the pure-Blood
> and files fallbacks ranked behind/around it per W3 evidence.

Decisions needing the user's nod are collected in §8. The load-bearing one:
the sweet-spot definition (§3.2).

---

## 1. Blood storage verdict — native SQLite exists (W3 missed it)

W3 audited Blood at toolchain **0.0.26** and concluded CSV/JSON exist but said
nothing about a database. That gap is now closed by direct inspection of the
pinned tag, plus a spike actually run this session.

### 1.1 Evidence in the Blood repo at v0.0.26

Inspected clone: `/tmp/opencode/blood-inspect2`, tag `v0.0.26` =
`5e39bf1df33b6f948a10ad29dc8060682bf0233d` (2026-12-28), the same pinned
toolchain as W3/synthesis §8. At that tag:

| Package | What it is | Evidence (path at v0.0.26) |
|---|---|---|
| `pkg/sql` | Dialect-neutral SQL interface: typed `@derive(sql.Row)`, bound `?` parameters, transactions, `sql.migrate`, batches. `caps: [.Clock]` only, no FFI/Fs/net. | `pkg/sql/package.blood`, `pkg/sql/README.md` (57 files under `pkg/sql/`) |
| `pkg/sql/sqlite` | SQLite adapter implementing `sql.Db` over `pkg/bsqlite`. Layers `sql.sqlite.Open(path, options)` (file, WAL, `foreign_keys=ON`, `synchronous=NORMAL`, `busy_ms=5000`), `Memory`, `MemoryWith`. No FFI of its own. | `pkg/sql/sqlite/package.blood` (`caps: [.Clock, .Fs, .Stdio]`), `pkg/sql/sqlite/README.md`, `pkg/sql/sqlite/sqlite.blood` |
| `pkg/bsqlite` | **Pure-Blood SQLite 3** reader + WAL writer: "Reads real databases … runs SQL scripts … No `unsafe`." Real SQLite file format (100-byte header, B-trees, WAL). | `pkg/bsqlite/README.md`, `pkg/bsqlite/package.blood` (308 files) |
| `std.sys.Process` | Subprocess: `std.sys.Process.run(cmd) -> std.sys.Output` exists at the tag. | `std/sys/process.blood` (line 477 at v0.0.26) |
| `std/crypto` sha256 | `std.crypto.sha256(data)`, `Sha256` streaming struct — image hashing is feasible. | `std/crypto/sha256.blood` |
| `pkg/csv`, `std/json` | As W3 found: CSV writer/reader, JSON encode/decode. | `pkg/csv/csv.blood`, `std/json.blood` |

So the answer to "native DB package? sqlite FFI? subprocess? files?" is:
**native package yes** (`sql` + `sql.sqlite` over pure-Blood `bsqlite`, no
FFI binding for us to write, no system `libsqlite3` needed); FFI exists in
the repo only as an interop shim (`pkg/bsqlite/compat/`, a C11
`libsqlite3`-shaped C ABI over `bsqlite` — for C callers, irrelevant here);
subprocess to the `sqlite3` CLI is possible (`std.sys.Process.run`) but is
strictly the fallback; files-only (JSON/CSV per run) works with the packages
W3 verified, but is the weakest option (§1.3).

### 1.2 Spike run this session — VERIFIED, not just read

Toolchain `blood 0.0.26 (#9278c48e)` (`/tmp/opencode/blood-home/toolchains/v0.0.26`),
throwaway project `/tmp/opencode/w8-spike` (outside this repo, not committed):

- `package.blood` deps: `Dep { name: "sql", caps: [.Clock] }`,
  `Dep { name: "sql.sqlite", caps: [.Clock, .Fs, .Stdio] }`, plus
  `Grant { via: ["sql.sqlite", "bsqlite"], caps: [.Clock, .Fs, .Stdio] }`
  (the transitive `bsqlite` grant `blood pkg add sql.sqlite` demands;
  `blood pkg lock` → "3 verified dependencies", `blood check` ok).
- `main` does `provide { std.sys.Host } { provide { sql.sqlite.Open("spike.db", .{}) } { … } }`,
  `sql.exec_script(CREATE TABLE runs…)`, inserts 3 runs (one frozen=1),
  reads back with `sql.query_as<RunRow>(…, [sql.text("G1")])` (bound `?`,
  `bool`/`f64` decode), and `sql.scalar<i64>("SELECT count(*)…", [])`.
- `sql.sqlite.Sqlite.pragma_exec("synchronous = FULL")` after open: accepted.
- Output file inspected with the system CLI (`sqlite3 3.54.1`):
  `spike.db` exists, `journal_mode = wal`, `synchronous = 2` (FULL), rows
  `1|G1|0|250.0|1200` etc. **A Blood-written database is a real SQLite file
  any other tool can read.** That single fact de-risks the whole design:
  the schema in §2 is plain SQLite, portable between drivers.

Not spike-verified (next spike, §8): `sql.migrate` + `sql.tx_write` wrapping
one run's ~15k particle inserts (ours: use one transaction — the API is
documented in `pkg/sql/README.md` at the tag, but bulk-insert ergonomics/perf
on 0.0.26 is **unverified**), and a Blood→`sqlite3`-CLI subprocess call
(signature exists; argv form for our binary is **unverified**).

Known limits that shape the design (all from `pkg/bsqlite/README.md` and
`pkg/sql/sqlite/README.md` at v0.0.26):

- **Durability footgun:** `Open` defaults to `synchronous = NORMAL`, which
  "can lose recent commits on power failure". **[proposed] fix, spike-verified
  above:** call `pragma_exec("synchronous = FULL")` right after open. Cost is
  irrelevant for a CLI that writes one run at a time.
- **Clock quirk (raw `bsqlite` only):** the low-level `Database` clock is
  stopped at 2026-12-15 until `set_clock_wall_ns` is called. The
  `sql.sqlite` layer stamps the real UTC clock before each statement, so use
  the layer, not raw `bsqlite` — and still insert timestamps explicitly from
  the app (§2), so runs are reproducible regardless of driver clocks.
- **Unsupported SQL** (bsqlite): `WITH RECURSIVE`, `RIGHT`/`FULL`/`NATURAL`
  joins, `REGEXP`, `ATTACH`, `EXPLAIN`, `ORDER BY` inside aggregates,
  `json_group_array/object`, `VACUUM INTO`. Our queries need none of these:
  plain `SELECT … WHERE col = ? … ORDER BY`, `LIKE`/`GLOB` if wanted,
  aggregates computed in Blood from fetched particle rows (§3). Do not let
  filters grow `REGEXP` — it will fail at runtime, not at authoring time.
- **WAL sidecars:** keep `psd.db-wal`/`-shm` with `psd.db` while a connection
  is open; back up by checkpointing (`Sqlite.wal_checkpoint`) then copying
  the single file. `VACUUM INTO` is unsupported, do not plan on it.
- Single writer is serialised by the layer (`busy_ms` waits, then
  `sql.Error.Busy`) — fine for a single-user CLI; no concurrency design.

### 1.3 Recommendation: Blood owns the DB; analysis engine is swappable

The user allows ~80% Blood + ~20% other language for accuracy (library
evaluation is W9's separate brief). That splits cleanly at one interface:
**Blood always owns storage** (single writer to the `.db`, §2); the
*analysis* that produces particle rows may be pure Blood **or** a
Python/subprocess sidecar (W3's fallback ladder rung 3, synthesis §8.3)
handing Blood rows of exactly the `particles` shape (equiv µm, Feret µm or
empty, area px) plus QC counters. Storage ranking, per W3 evidence:

| Option | Effort | Risk | Verdict |
|---|---|---|---|
| **A. `sql.sqlite.Open` in Blood (storage primary)** | S: deps + grants above (~10 lines of `package.blood`); store module wraps `sql.migrate`, `tx_write`, bound queries | Pre-alpha churn — mitigated by pinning 0.0.26 + `package.lock` (already the project rule, synthesis §8); durability footgun — mitigated by `synchronous=FULL` | **RECOMMENDED storage layer.** Real relations, joins for compare, transactions, one file the user can back up / open in any sqlite tool |
| **A′. Blood DB + Python analysis sidecar (co-primary engine)** | M: `std.sys.Process.run` wrapper (`std/sys/process.blood`, exists at tag) + a versioned row-exchange format (CSV on stdout/file is enough at N≤15k) + W9's library choice | Two runtimes to install; sidecar version must be recorded per run (`engine`/`engine_version`, §2) or results stop being reproducible; exchange-format drift | **Legitimate, not a failure.** Preferred the moment W9 shows a Python CV library (e.g. OpenCV/skimage watershed-class segmentation, synthesis §8.3 rung 3) beats hand-written Blood segmentation on filter-grind photos. Sidecar **never writes the DB itself** — one writer (Blood) keeps transactions/WAL sane; it returns rows, Blood validates and inserts |
| B. FFI to C `libsqlite3` (storage) | M–L: own C shim, `c_sources`/libs wiring (mechanism exists per W3) | Two ABIs to maintain for zero benefit over A | Rejected — A already is SQLite without FFI |
| C. Subprocess `sqlite3` CLI as the *storage driver* via `std.sys.Process.run` | S–M: argv handling, quoting, per-call process spawn; bulk insert = one generated `.sql` script on stdin/file | Needs `sqlite3` on PATH (present here, not guaranteed everywhere); spawn-per-query latency; argv form unverified in Blood | **Fallback only.** Same `.db` file and same DDL as A, so swapping driver = swapping the store module. Use only if A breaks on a toolchain upgrade |
| D. Files only: one JSON+CSV per run (no DB) | S: `pkg/csv` + `std/json` exist (W3 §2) | Every list/compare re-scans and re-parses the whole directory by hand; no constraint enforcement; N files to keep consistent; a half-written run is a corrupt run unless we reinvent atomicity | Rejected as primary (violates "everything stored in a database"). Kept as **export format** (§6 `psd export`) and as the sidecar *exchange* format in A′ — backup/interop with Gagné-style CSV workflows, importable later |

Effort scale as in synthesis §8.2 (S ≤2 days). Note W3's CSV row was
"EXISTS-adjacent, not run in spike" — option D's export path (and A′'s
exchange path, same format) should get the same half-day spike treatment
before it is promised. Engine choice never changes the schema: `runs.engine`
records `blood-pure` vs e.g. `python:<script>@<version>` per run (§2), so a
mixed history stays auditable and comparable.

---

## 2. Database schema (SQLite DDL, migration v1)

One `.db` file. Four tables: `runs`, `particles`, `run_stats`, `settings`.
`schema_migrations` is created/managed by `sql.migrate` itself (documented in
`pkg/sql/README.md`); we never create it by hand. **[proposed]** apply via
`sql.migrate([Migration { version: 1, name: "init", up: "<DDL below>" }])`
on every open (already-applied versions are skipped/checksummed by the layer).

```sql
CREATE TABLE settings (
    key        TEXT PRIMARY KEY,
    value      TEXT NOT NULL,
    updated_at TEXT NOT NULL          -- ISO-8601 UTC, app-supplied
);

CREATE TABLE runs (
    id                  INTEGER PRIMARY KEY,
    created_at          TEXT NOT NULL,   -- ISO-8601 UTC, app-supplied (not SQL 'now')
    -- the ONLY five user-supplied metadata fields:
    grinder_name        TEXT NOT NULL DEFAULT '',
    grinder_setting     TEXT NOT NULL DEFAULT '',  -- verbatim: '12 clicks', '7.5', '250 µm'
    grinder_setting_num REAL,            -- derived sort/compare helper: filled only if
                                         -- the entered text is a bare number, else NULL
    coffee_name         TEXT NOT NULL DEFAULT '',  -- name/type as entered, e.g. 'Sidamo Guji washed'
    processing          TEXT NOT NULL DEFAULT '',  -- 'washed' | 'natural' | 'anaerobic honey' | …
    coffee_frozen       INTEGER NOT NULL DEFAULT 0 CHECK (coffee_frozen IN (0, 1)),
                                                   -- 1 = frozen beans pre-grind, 0 = room temp
    -- system-captured technical fields (never prompted as metadata):
    tray_label          TEXT NOT NULL DEFAULT 'white matte tray',
    scale_label         TEXT NOT NULL DEFAULT '1:2',  -- POC primary (filter/coarse); '1:1' secondary
    magnification       REAL,                      -- numeric scale if known, else NULL
    calibration_um_per_px REAL NOT NULL CHECK (calibration_um_per_px > 0),
    calibration_method  TEXT NOT NULL DEFAULT '',  -- 'ruler' | 'config preset' | 'beads' | …
    cutoff_px           REAL NOT NULL CHECK (cutoff_px > 0),   -- default 10 (W2 §6.4)
    cutoff_um           REAL NOT NULL CHECK (cutoff_um > 0),  -- = cutoff_px × µm/px unless overridden
    n_images            INTEGER NOT NULL DEFAULT 1 CHECK (n_images >= 1),
    n_particles         INTEGER NOT NULL DEFAULT 0 CHECK (n_particles >= 0), -- accepted, ≥ cutoff
    n_rejected_edge     INTEGER NOT NULL DEFAULT 0,
    n_clumped           INTEGER NOT NULL DEFAULT 0,
    image_path          TEXT,        -- file actually decoded by the pipeline (after any
                                     -- conversion below); prefer relative to the data dir
    capture_format      TEXT NOT NULL DEFAULT '' CHECK (capture_format IN
                        ('', 'JPEG', 'RAW', 'TIFF', 'PNG', 'OTHER')),
                                     -- format as captured, even though POC consumes JPEG.
                                     -- RAW decode is MISSING in Blood (W3) — future-work:
                                     -- a RAW/TIFF capture would land here with its
                                     -- conversion recorded, never silently normalised away
    source_filename     TEXT NOT NULL DEFAULT '',  -- basename as imported, e.g. 'DSCF1204.JPG'
    image_sha256        TEXT,        -- of the SOURCE capture file, lowercase hex (64), else NULL
    image_bytes         INTEGER,     -- source capture size in bytes
    conversion_step     TEXT NOT NULL DEFAULT 'none',
                                     -- what turned capture into image_path, verbatim, e.g.
                                     -- 'none (JPEG decoded direct)' | 'RAW→TIFF (dcraw, future)'
                                     -- | 'TIFF 16-bit→8-bit PNG gamma (future)'.
                                     -- 'none' is the only POC value; the column exists so a
                                     -- future RAW/TIFF path cannot enter the DB unlabelled
    engine              TEXT NOT NULL DEFAULT 'blood-pure',  -- 'blood-pure' | 'python:<script>'
    engine_version      TEXT NOT NULL DEFAULT '',            -- sidecar/toolchain version (§1.3 A′)
    overlay_path        TEXT,        -- QA outline PNG produced for this run
    qc_flags            TEXT NOT NULL DEFAULT '',  -- ';'-joined: 'low_n', 'high_clump', …
    qc_notes            TEXT NOT NULL DEFAULT '',
    app_version         TEXT NOT NULL DEFAULT '',
    toolchain_version   TEXT NOT NULL DEFAULT '',
    stats_version       INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE particles (
    run_id              INTEGER NOT NULL REFERENCES runs(id) ON DELETE CASCADE,
    particle_idx        INTEGER NOT NULL,   -- 0-based, labelling order within the run
    equiv_diameter_um   REAL NOT NULL CHECK (equiv_diameter_um > 0),
    feret_um            REAL CHECK (feret_um IS NULL OR feret_um > 0),
    area_px             INTEGER NOT NULL CHECK (area_px > 0),
    PRIMARY KEY (run_id, particle_idx)
);
CREATE INDEX idx_particles_run_diam ON particles (run_id, equiv_diameter_um);

CREATE TABLE run_stats (
    run_id            INTEGER PRIMARY KEY REFERENCES runs(id) ON DELETE CASCADE,
    computed_at       TEXT NOT NULL,
    stats_version     INTEGER NOT NULL DEFAULT 1,
    diameter_definition TEXT NOT NULL DEFAULT 'equiv_area',  -- headline basis, always stated
    quantile_method   TEXT NOT NULL DEFAULT 'loglinear_Q_vs_ln_d_v1',
    cutoff_um         REAL NOT NULL,        -- snapshot at compute time (audit trail)
    n_used            INTEGER NOT NULL,
    dn10_um REAL, dn50_um REAL, dn90_um REAL,          -- by number (native)
    dv10_um REAL, dv50_um REAL, dv90_um REAL,          -- by volume (derived ∝ d³)
    ds50_um REAL,                                      -- by surface (export/detail)
    d32_um  REAL NOT NULL,                              -- Sauter mean Σd³/Σd²
    d43_um  REAL NOT NULL,                              -- De Brouckère Σd⁴/Σd³
    span_vol REAL NOT NULL,                             -- (dv90 − dv10) / dv50
    fines_vol_pct_100    REAL NOT NULL,                 -- volume % < 100 µm, of detected ≥ cutoff
    boulders_vol_pct_1000 REAL NOT NULL,                -- volume % > 1000 µm
    n_below_100_um INTEGER NOT NULL DEFAULT 0,          -- tail counts (effective-N honesty, W4 §6)
    n_above_1000_um INTEGER NOT NULL DEFAULT 0,
    sweet_lo_um REAL NOT NULL,
    sweet_hi_um REAL NOT NULL,
    sweet_spot_pct REAL NOT NULL,                       -- volume % in [sweet_lo, sweet_hi]
    sweet_spot_def TEXT NOT NULL,                       -- e.g. 'vol_[0.80,1.25]xDv50_v1'
    mode_vol_um REAL,                                   -- main-peak mode, log bins; NULL if no clear peak
    mode_bin_ln_width REAL,                             -- ln bin width used for the mode (stated with it)
    kde_weighting TEXT,                                 -- 'volume' | 'number' | NULL (KDE not computed)
    kde_bandwidth_ln REAL,                              -- h in ln-µm units (see §3.3)
    kde_n_eff REAL,
    kde_grid_n INTEGER,
    kde_lo_um REAL, kde_hi_um REAL
);
CREATE INDEX idx_runs_grinder ON runs (grinder_name COLLATE NOCASE);
CREATE INDEX idx_runs_coffee  ON runs (coffee_name  COLLATE NOCASE);
CREATE INDEX idx_runs_frozen  ON runs (coffee_frozen);
CREATE INDEX idx_runs_created ON runs (created_at);
```

Design notes, each a deliberate small choice:

- **Store all particles, not bins-only.** A run is ~1–15k particles
  (synthesis §5.6). At ~35 bytes/row in SQLite that is ~0.05–0.5 MB per run —
  negligible next to the 8 MB JPEG. In return: any cutoff, binning, quantile
  convention, or sweet-spot definition can be recomputed later without the
  photo (W4 §5.3's "export so any cutoff can be recomputed" taken to its
  conclusion); a calibration correction is one `UPDATE … area_px`-based
  recompute (below); and the KDE (§3.3) needs the raw points anyway. Bins-only
  would save ~100 rows/run and irreversibly bake in today's cutoff/bin
  choices. Bins are a *render-time* derivation from particles — no bins table
  in v1. (A materialised `run_bins` cache is a possible v2 migration if
  rendering ever gets slow; it is not needed.)
- **`area_px` is the nearest thing to ground truth; `equiv_diameter_um` is
  derived but stored.** `d_eq = sqrt(4·area_px/π) × calibration_um_per_px`
  (synthesis §6.7). Storing both costs 8 bytes/particle and buys: SQL-side
  range queries on diameter (`idx_particles_run_diam`), and recalibration after
  the fact (`UPDATE particles SET equiv_diameter_um = …` + recompute stats +
  bump `stats_version`) if a session's µm/px turns out wrong.
- **`feret_um` nullable, MVP writes NULL.** Max-Feret needs a convex hull
  (W3: v2, "MISSING — write it"). The column exists now so v2 is an additive
  migration, and so MVP code paths already handle "no Feret". Feret is never
  silently substituted for the headline diameter (synthesis §6.7).
- **`run_stats` is a table, not a view.** Quantiles/D[3,2]/KDE parameters are
  computed in Blood (log-linear interpolation, weighted KDE — §3) and stored
  with `stats_version` + method strings, so a datasheet regenerated in a year
  reproduces bit-identical headline numbers even if code moved on. The
  snapshot columns (`cutoff_um`, `diameter_definition`, `sweet_spot_def`) make
  each stats row self-describing after later settings changes. A convenience
  `v_runs` join view (runs ⋈ run_stats) is a trivial migration v2 if compare
  queries get long; plain joined `SELECT`s are fine for v1's handful of queries.
- **Free text for grinder/coffee/processing — no lookup tables.** **[proposed]**
  One user, arbitrary strings ("1Zpresso K-Max", "EK43S loaner", "Sidamo —
  gift, unknown process"). Lookup tables would need create/manage UI for data
  a single user types once per run, and grinder *settings* are not even the
  same kind of thing across grinders (clicks vs µm vs 0–40 dial), which is why
  `grinder_setting` is TEXT verbatim with `grinder_setting_num` as an optional
  derived helper (filled automatically only when the text is a bare number;
  used for sorting, never shown as a prompt). Filtering uses
  `COLLATE NOCASE` equality / `LIKE` on the text. The cheap v2 upgrade —
  `SELECT DISTINCT grinder_name FROM runs` autocomplete in the CLI — needs
  **no** schema change, which is exactly why lookups are premature now.
- **`settings` table = prompt minimisation (§6).** Keys: `last_grinder_name`,
  `last_grinder_setting`, `last_coffee_name`, `last_processing`,
  `last_coffee_frozen` (`0`/`1`), `tray_label`, `default_scale` (seed `1:2` —
  POC primary for filter/coarse), `calibration_um_per_px_1to2`
  (seed 6.08, W2 §2.2 — primary preset), `calibration_um_per_px_1to1`
  (seed 3.04, secondary/fines-check preset; both are starting presets only,
  per-session calibration overrides and is what `_um_per_px` on the run records),
  `cutoff_px` (seed 10),
  `sweet_lo_factor` / `sweet_hi_factor` (seed 0.80 / 1.25, §3.2),
  `kde_enabled` (seed 1), `hist_bin_ln_width` (seed ln√2 ≈ 0.34657, W4 §7.5).
  Updated only on a successful `add`.
- **One photo = one run in v1.** `image_path`/`image_sha256` are singular per
  the brief. Multi-frame runs (merge 12 photos, Gagné-style, synthesis §5.6)
  become a migration-v2 `run_images` table; until then the user adds frames as
  separate runs and selects them together in `compare` — which already works.
  `n_images` anticipates that count without pretending v1 merges frames.
- Timestamps are TEXT ISO-8601 UTC supplied by the app, not SQL defaults —
  immune to the raw-`bsqlite` stopped-clock trap (§1.2) and trivially
  sortable/diffable. `image_sha256` via `std.crypto.sha256` (§1.1) is taken
  over the **source capture** at import, alongside `source_filename`,
  `capture_format` and `image_bytes`; `image_path` is the file the pipeline
  actually decoded (post-conversion). POC consumes JPEG direct
  (`conversion_step='none'`), but the four capture columns are populated from
  day one so a future RAW/TIFF route (W3: RAW decode missing in Blood —
  conversion would be an external step, recorded here) enters the database
  labelled rather than normalised away, and a moved photo is detectable
  by hash, not silently lost.

Insert path **[proposed]**: one `sql.tx_write` transaction inserts the `runs`
row, all `particles` rows, and the `run_stats` row; any failure rolls back
all three. A failed analysis therefore leaves no half-run in the database —
the photo is simply re-runnable. (Transaction-for-bulk-insert ergonomics on
0.0.26 unverified, §1.2 spike list.)

---

## 3. Metric definitions (precise)

Base layer is synthesis §7 / W4 §1–2, restated tightly so an implementer needs
nothing else. Particle *i*: headline diameter `d_i` = area-equivalent µm.
Weightings: number `w_i ∝ 1`, surface `w_i ∝ d_i²`, volume `w_i ∝ d_i³`
(π/6 cancels). All volume figures are **derived** under the §7.3 assumptions
(one shape factor, one density, spheres) and every output prints them
(synthesis §7.5 footer, §5 below).

### 3.1 Empirical quantiles, means, tails (headline numbers)

- **Quantile convention [proposed, from W4 §1.1]:** sort accepted particles
  (`d_i ≥ cutoff_um`) ascending; form the weighted empirical CDF
  `F(d)` = (weight ≤ d) / (total weight) per weighting; the x-quantile is
  log-linearly interpolated in `ln d` between the bracketing particles:
  `ln d_x = ln d_{k−1} + (x/100 − F_{k−1})/(F_k − F_{k−1}) · (ln d_k − ln d_{k−1})`,
  `d_x = exp(ln d_x)`; below the first particle → `d_1`, above the last →
  `d_N` (never extrapolate); zero-width brackets (duplicate diameters) are
  skipped. This one convention defines Dn10/50/90, Dv10/50/90, Ds50 and
  every threshold fraction below. Unit-test anchor (W4 §1.3/synthesis §7.6,
  recomputed there): 1000 × 100 µm + 1 × 1000 µm → Dn50 = 100 µm,
  D[3,2] = 182 µm, D[4,3] = 550 µm.
- **D[3,2]** `= Σnᵢdᵢ³ / Σnᵢdᵢ²`; **D[4,3]** `= Σnᵢdᵢ⁴ / Σnᵢdᵢ³`.
  **Span (volume)** `= (Dv90 − Dv10)/Dv50`, always labelled volume-basis.
- **Fines** = `100·Qv(100 µm)`; **boulders/oversize** = `100·(1 − Qv(1000 µm))`, where
  `Qv(T)` for a threshold between particles uses the same log-linear
  interpolation of the volume CDF. Both are "% of detected ≥ cutoff",
  printed as such (W2 §6.4). Tail counts `n_below_100_um` / `n_above_1000_um`
  stored alongside so a Dv90 resting on 3 particles is visibly resting on 3.
  **POC (filter, primary 1:2) caveats, both printed on the datasheet:**
  (a) at the 1:2 cutoff (~61 µm) the <100 µm band is only partially observed
  ([61,100) µm), so fines % is understated vs a 1:1 measurement — flag
  `fines_partially_observed` whenever `cutoff_um > 50` **[proposed]**;
  (b) >1000 µm is the coarse tail of the *main* filter population
  (main peak ~500–1200 µm), not outliers by definition (W4 §7.2) — datasheet
  label is "oversize >1000 µm", with the n-count beside it doing the
  honesty work.
- **Mode** = centre (geometric mean of edges) of the fullest volume log-bin
  among bins **above 100 µm** (main peak; the fines peak is reported as
  present/absent in QC notes, not as "the mode"), bin width stated
  (`mode_bin_ln_width`, default √2 series). For the filter POC the expected
  main-peak neighbourhood is ~500–1200 µm (indicative, §scope) — a mode far
  outside it is a prompt to check prep/segmentation, not an automatic fail.
  NULL if the top two bins tie —
  B mode from a tie is noise dressed as a number. **[proposed]** exactly this
  tie rule; W4 §1.4 warns every mode depends on weighting + binning.

### 3.2 Sweet spot — RECOMMENDED definition, needs user's nod

> **RECOMMENDED [proposed]: sweet-spot % = volume % within
> `[0.80 × Dv50, 1.25 × Dv50]`, computed empirically as
> `100·(Qv(1.25·Dv50) − Qv(0.80·Dv50))` (§3.1 interpolation), stored with its
> bounds and definition string `vol_[0.80,1.25]xDv50_v1`.**

Why log-symmetric bounds: `1/0.80 = 1.25`, so the band is `Dv50 ×/÷ 1.25` —
equal *multiplicative* distance either side, i.e. `ln Dv50 ± ln 1.25`
(±0.223 ln units) on the log axis every chart in this app uses. The geometric
mean of the bounds is exactly `Dv50`; the band is centred on the median in
the same geometry in which coffee distributions are spread (decades, lognormal-ish,
W4 §3). An arithmetic ±20% band `[0.80, 1.20]×Dv50` would be asymmetric in ln
(−0.223 / +0.182) and its log-centre sits at 0.98×Dv50 — a small but real
tilt for no benefit.

Alternatives (all **[proposed]**, switchable in `settings` — recompute is free
because particles are stored, §2; the definition string in `run_stats` records
which one produced each stored number):

| Variant | Band (× Dv50) | ln-symmetric? | Character |
|---|---|---|---|
| **Log ±25% (recommended)** | [0.80, 1.25] | yes (±0.223) | "within a factor 1.25 of my median" — a width/concentration measure |
| Log ±10% | [0.909, 1.10] | yes (±0.095) | strict; most grinds will score low — good discriminator, bad headline |
| Log ±50% | [0.667, 1.50] | yes (±0.405) | lenient; approaches span-like information |
| Arithmetic ±10% | [0.90, 1.10] | no | familiar %, slightly under-weights the coarse side in ln |
| Arithmetic ±25% | [0.75, 1.25] | no | familiar %, wider below the median than above in ln |

Honesty box, printed in the datasheet footer (§5): **this % is centred on the
run's own Dv50, so it measures concentration/width around the median, not
closeness to any externally-correct grind.** Two runs can both score 60% with
different Dv50s. No cited standard for a coffee "sweet spot" band was found in
the W1–W4 annexes — this definition is ours and needs the user's nod (§8).
A fixed-target variant ("volume % within `[0.8, 1.25] × Dv50` of a *reference
run*") is a compare-time computation (§4), not a stored per-run stat.

### 3.3 KDE spec — Gaussian KDE on ln d, display smoothing only

Purpose: when the empirical histogram is noisy (few hundred particles, coarse
bins), a smoothed curve helps the eye judge peak/valley positions. It never
feeds a headline number (§3.1 numbers are always empirical).

- **Transform:** `y_i = ln d_i` for accepted particles. Working in ln space
  removes the `d = 0` boundary problem by construction (diameters are
  strictly positive; a Gaussian kernel on raw `d` would spill mass below 0
  and bias near the boundary — the standard boundary-bias failure
  [S3][S4][S5]). This is the log-transform KDE: estimate the density of
  `ln d`, back-transform only via `f_d(d) = f_y(ln d)/d` if a per-µm density
  is ever needed [S4]. Our charts plot **density per ln µm** (area-preserving
  on a log axis), so no back-transform is applied for display.
- **Kernel & weights:** Gaussian kernel, weighted:
  `f̂(y) = Σᵢ w̃ᵢ · (1/(h√(2π))) · exp(−(y−yᵢ)²/(2h²))`, `Σw̃ᵢ = 1`.
  Two weightings, never mixed in one curve: **volume** (`w_i ∝ d_i³`, the
  headline-chart KDE, matching the volume histogram) and **number**
  (`w_i = 1`, detail only, `--kde number`).
- **Bandwidth — Silverman rule-of-thumb on ln d (R `bw.nrd0` form).**
  Scraped R documentation: "`bw.nrd0` … defaults to 0.9 times the minimum of
  the standard deviation and the interquartile range divided by 1.34 times
  the sample size to the negative one-fifth power (= Silverman's 'rule of
  thumb', Silverman 1986, eq. 3.31)" [S1]. Adopted verbatim, on `y = ln d`:
  `h = 0.9 · min(sd_y, IQR_y/1.34) · n_eff^(−1/5)`, where `sd_y` and `IQR_y`
  are the **weighted** sd/IQR under the same weighting as the curve
  (weighted population sd — no Bessel correction, **[proposed]**;
  weighted quartiles via the §3.1 convention on `y`), and
  `n_eff = (Σw)² / Σw²` is the effective sample size (the definition SciPy
  documents for unequally weighted points [S2]; for number weighting
  `n_eff = N`). If `IQR_y = 0` but `sd_y > 0`, fall back to `sd_y` alone
  (R guarantees a positive result in that case [S1]). Naming matters:
  SciPy's `bw_method='silverman'` is a *different* rule (`(3n/4)^(−1/5)·σ`,
  no IQR — SciPy's own docs warn it "is not the same as 'Silverman's rule
  of thumb'" [S2]). Our stored `kde_bandwidth_ln` is always the `bw.nrd0`
  form above; call it `silverman_nrd0` in code so nobody "fixes" it to
  SciPy's later.
- **Floor/cap [proposed]:** `h ← max(h, 0.25 × hist_bin_ln_width)` and
  `h ← max(h, 0.02)` (ln units), so the curve can never be spikier than a
  quarter of the histogram bin the user is looking at (default bin ln√2 →
  floor ≈ 0.087), and coincident-quartile pathologies can't produce `h ≈ 0`.
  No cap beyond the formula: `min(sd, IQR/1.34)` already bounds `h ≤ 0.9·sd`.
  If `sd_y = IQR_y = 0` (all particles one size) there is no KDE — flag
  `kde_degenerate` in QC, draw the histogram only. Record `h`, weighting,
  `n_eff`, grid limits in `run_stats` (§2).
- **Grid & renormalisation:** fixed grid, 256 points, equal in ln, from
  `ln(cutoff_um)` to `ln(max d_i)` — the measured range of the *detected*
  population. Evaluate `f̂` on the grid, then renormalise so the trapezoidal
  integral over the grid equals 1 (kernel mass spilled outside the measured
  range is trimmed and the density rescaled — truncated-KDE renormalisation
  as practised e.g. by SAS PROC KDE [S6]). The cutoff is an artificial
  measurement boundary, not a physical zero: the renormalised curve is the
  density **of detected particles ≥ cutoff**, and the datasheet says so.
- **When shown — always, with the histogram:** **[proposed]** no "is it
  noisy?" detector heuristic. Every density chart draws **both** the volume
  histogram (bars scaled to density per ln µm: bin volume-fraction ÷ bin
  ln-width, so bars and curve are directly comparable) **and** the KDE line,
  unless `--no-kde`. The histogram is the guardrail.
- **Bimodality warning (why the guardrail matters):** normal-reference
  bandwidths (Silverman/Scott) are derived for unimodal data; SciPy's docs
  state the estimate "works best for a unimodal distribution; bimodal or
  multi-modal distributions tend to be oversmoothed" [S2] — and coffee *is*
  characteristically bimodal (fines peak + main peak, W4 §1.4). So the KDE may
  merge the fines/main valley. Never read a KDE peak/valley/mode as a result;
  if a KDE peak position is displayed at all it is labelled
  "KDE peak (display only)". Territory beyond this — cross-validated
  bandwidths (`bw.ucv` etc. [S1]) — is explicitly out of MVP scope.
- **QC flag:** `kde_low_neff` when volume-weighted `n_eff < 100` (a few
  boulders carrying the volume; the curve is then a couple of kernels with
  delusions of smoothness). Heuristic threshold **[proposed]**.
- Cost: 256 grid points × N particles exponentials ≈ 3.8M `exp` at N=15k —
  trivial; no FFT, no binning approximation. Pure f64 loops (`std.math`
  exp/log exist per W3).

---

## 4. Comparison UX flow

The unit of comparison is the stored run. Flow **[proposed]**:

1. **Browse/filter.** `psd list` prints recent runs (table in §6). Filters
   narrow by the five metadata fields: `--grinder`, `--coffee`,
   `--processing`, `--frozen` / `--room-temp`, `--setting` (exact text, plus
   numeric range if `grinder_setting_num` is filled), `--since`, `--limit`.
   Matching on grinder/coffee is case-insensitive (§2 indexes).
2. **Select.** Primary, unambiguous: explicit ids — `psd compare 12 15 18`.
   Convenience: resolve a filter set to ids (`psd compare --grinder "K-Max"
   --frozen`, or `--last 3`) — the datasheet header then records the
   *resolved id list and the filter used*, so the output is reproducible
   after more runs are added. Minimum 2 runs; warn (don't refuse) above 6
   overlaid curves. **[proposed]**
3. **Overlay datasheet** (§5 comparison variant) with three artefacts:
   - **Combined cumulative-by-volume chart:** one `Qv(d)` curve per run on a
     log-µm axis (axis auto-ranged to the union of particle ranges, padded to
     the √2 grid), Dv10/50/90 tick markers per curve, vertical line at
     100 µm, 100 µm-below region shaded as "fines (partially observed at 1:2)".
     A faint indicative filter main-peak zone (~500–1200 µm, §scope) may be
     shaded as orientation only — labelled "indicative, not a target" — or
     omitted; **[proposed]** include it, off with `--no-ref-band`. This is the
     grind-size-placement chart (W4 §5.2 headline).
   - **Density chart:** per-run volume log-bin histograms (grouped or
     translucent-overlaid) with the §3.3 KDE line per run on the same
     per-ln-µm scale. Legend entry per run: `#id grinder setting frozen?`.
   - **Delta table:** rows = Dn10/50/90, Dv10/50/90, D[3,2], D[4,3], span,
     fines %, boulders %, sweet-spot % (+ its band), mode. Columns = one per
     selected run, sub-headed with that run's **N, cutoff µm, scale, µm/px**
     (a value without its basis is not a value — synthesis §7.5), plus a
     **Δ vs first-selected run** column: absolute Δ for µm/% quantities
     (`ΔDv50 = −35 µm`), percentage-points explicitly labelled `pp` for
     percent quantities (`Δfines = +4.2 pp`, never `%`), and relative Δ% for
     diameters alongside (grinder steps are multiplicative — W2). The
     reference run is named in the header ("Δ vs #12").
   - **Reference-band variant (compare-time only):** `psd compare … --sweet-ref first`
     additionally reports, per run, volume % within `[0.80, 1.25] × Dv50(#ref)`
     — the fixed-target reading of §3.2 that the per-run stored stat cannot
     express. **[proposed]**, cheap because particles are stored.
4. **QC gate banners (printed, not silent):** if selected runs differ in
   cutoff (e.g. 30 µm @1:1 vs 61 µm @1:2), banner: *"cutoffs differ —
   Dn/fines/sweet-spot are not like-for-like; Dv quantiles compared above the
   higher cutoff only with caution"* (the two-scale warning, synthesis §5.7 —
   runs are never concatenated or silently merged). If any run carries
   `low_n` / `high_clump` / `kde_low_neff`, banner lists it. Repeat runs of
   the same grinder+setting+coffee are shown side-by-side as selected; no
   automatic grouping/averaging in MVP (averaging repeats is v2 and must
   carry the §9 repeatability spread with it).

Terminal-only comparison (`psd compare 12 15` without `--out`) prints steps
1–2 text + the delta table, no charts — the full artefact is the datasheet.

---

## 5. Datasheet layout (one page)

Single-run and comparison share the skeleton; comparison replaces the
headline table with §4's per-run columns + Δ, and the header lists every
selected run. Mock (values illustrative, structure literal):

```text
┌──────────────────────────────────────────────────────────────────────┐
│ PARTICLE-SIZE DATASHEET · run #12 · 2026-12-29 · psd 0.1.0 / blood 0.0.26 │
│ Grinder: 1Zpresso K-Max    Setting: 12 clicks                         │
│ Coffee:  Sidamo Guji       Processing: washed                        │
│ Beans:   frozen before grinding: NO                                   │
├──────────────────────────────────────────────────────────────────────┤
│ QC   N=980 accepted (≥cutoff) · 14 edge-rejected · 22 clumped        │
│      flags: fines_partially_observed (1:2 cutoff 61 µm)              │
│      capture: JPEG · DSCF1204.JPG · sha256:9f3c…e1 · conversion: none│
│      tray: white matte tray · scale 1:2 · 6.08 µm/px (ruler)          │
│      cutoff: 10.0 px = 60.8 µm · overlay: DSCF1204.overlay.png        │
├───────────────────────────────┬──────────────────────────────────────┤
│ Measure (µm unless stated)    │ by number │ by volume │ surface      │
│  D10 / D50 / D90              │ 180/420/810 │ 280/720/1250│  —/—/—   │
│  D[3,2] Sauter                │     —      │      390    │            │
│  D[4,3] De Brouckère          │     —      │      830    │            │
│  Span (vol) (Dv90−Dv10)/Dv50  │     —      │      1.35    │            │
│  Fines <100 µm (vol % of det.)│     —      │       4.6 %  │ n<100=210  │
│    (band [61,100) only at 1:2)│     —      │              │            │
│  Oversize >1000 µm (vol %)    │     —      │      18.4 %  │ n>1000=88  │
│  Sweet spot (vol %)           │     —      │      38 %    │            │
│    band [0.80,1.25]×Dv50 = [576, 900] µm                               │
│  Main-peak mode (vol, √2 bins)│     —      │      650     │            │
├───────────────────────────────┴──────────────────────────────────────┤
│ [chart 1] Cumulative by volume Qv(d), log µm axis, Dv10/50/90 ticks, │
│           100 µm line          DSCF1204-cumulative.png               │
│ [chart 2] Volume histogram (√2 bins, density per ln µm) + Gaussian   │
│           KDE on ln d (h=0.118 ln µm, vol-weighted, n_eff=38)        │
│           DSCF1204-density.png                                       │
├──────────────────────────────────────────────────────────────────────┤
│ Assumptions & method (every datasheet, no exceptions — synth. §7.5): │
│ diameter = area-equivalent √(4A/π); volume ∝ d³ assumes one shape    │
│ factor & density (fines/boulders caveat); quantiles log-linear in    │
│ ln d (loglinear_Q_vs_ln_d_v1); % are of detected ≥60.8 µm only —     │
│ fines <100 µm partially observed at 1:2; capture/conversion as QC;   │
│ sweet spot = vol% in [0.80,1.25]×Dv50 (own median — width measure,    │
│ not a target); KDE is display-only, numbers are empirical;           │
│ N, cutoff, scale, calibration as in QC block above. Generated …      │
└──────────────────────────────────────────────────────────────────────┘
```

Comparison variant deltas from the mock: header becomes one mini-block per
run (the five metadata fields each — this is where "compare frozen vs room"
is legible at a glance); headline table gains a column per run (sub-headed
`N=… · cutoff …µm · 1:2`) plus the Δ-vs-reference column (§4); charts carry
one curve/legend entry per run; footer adds the resolved selection
(`runs 12,15,18 via --grinder K-Max --frozen`) and any QC banner (§4.4).
Frozen renders as `frozen before grinding: YES/NO` — the plain-English
expansion of the flag, semantics **needs user confirmation** (§8: beans
frozen pre-grind is assumed; if the user means something else the label
changes, the column doesn't).

**Formats Blood can realistically emit [proposed]:**

- **Markdown datasheet (`.md`) — primary.** Own text template written with
  `std.sys.Fs.write_atomic` (W3 §2: `pkg/md` *parses* Markdown, it does not
  generate it — we own the template, which for a fixed layout is a non-event).
  Charts referenced as sibling PNG/SVG files. Diffable, printable via any
  MD renderer.
- **Chart PNGs via own drawing — primary images.** W3 §8 render module:
  draw rects/lines into an RGBA buffer → `pkg/image` PNG encode. Cumulative
  + density charts, and the mandatory photo overlay QA PNG (W2 §6.9), are
  all this same mechanism. **Open risk:** text labels inside a raster need a
  font; whether `pkg/image` offers any text primitive is **unverified**
  (W3 did not report one). Spike gate (§8): if none, either write a tiny
  5×7 bitmap font (contained, ~1–2 days) or ship charts as SVG.
- **SVG charts (`.svg`) — cheap alternate, recommended first if the font
  spike fails.** Hand-written `<rect>/<polyline>/<text>` text (W3 §8 lists
  this explicitly as viable); browsers render the fonts, files stay
  diffable and infinitely scalable, and they embed in the HTML datasheet
  verbatim. `--svg` flag; PNG remains the overlay/export raster.
- **HTML datasheet (`.html`) — optional single-file.** Hand-templated text
  (same template as Markdown) referencing the chart files, or inlining SVG.
  This is the "open it and print to PDF" path.
- **PDF — not promised.** No PDF writer was verified in W3 or this session;
  Markdown/HTML → browser print is the honest route. Do not add a PDF
  dependency for a v1 datasheet.
- **CSV/JSON export** (`psd export`): particles CSV (`pkg/csv`) and run JSON
  (`std/json`) — the §1.3-D fallback made useful.

Filenames: `datasheet-run12.md`, `datasheet-compare-12-15-18.md`, charts
`<stem>-cumulative.png/.svg`, `<stem>-density.png/.svg`, in `--out DIR`
(default `./datasheets/` **[proposed]**). Regeneration is idempotent from the
DB alone (particles + stored stats + settings); the photo is never re-read
to redraw a datasheet.

---

## 6. CLI UX (Blood MVP: CLI-first, no GUI — W3 §8)

Program name `psd`. **[proposed]** command surface; every flag below is
behaviour, not a claim about Blood argv APIs (W3 spike-proved
`@derive(cli.Command)` — module 9). Guiding rule: **the five metadata fields
are the only things ever asked for, and usually not even asked** — precedence
per field: explicit flag → `settings` last-value → built-in default →
interactive prompt (tty only, default shown) → error listing what's missing.

```text
psd init [--db PATH]                        # create DB + run migrations; print DB path
psd template [--out template.md]            # print/write a blank run-sheet skeleton
                                            # (the 5 metadata fields + example values).
                                            # Documentation aid only — nothing parses it back.

psd add <photo.jpg> [options]               # analyse ONE photo, store run+particles+stats
    --grinder TEXT  --setting TEXT  --coffee TEXT  --processing TEXT
    --frozen | --room-temp                  # default: last value (first run: room-temp)
    --db PATH                               # default: $PSD_DB or ./psd.db
    --scale 1:2|1:1                         # default 1:2 (POC primary, filter/coarse);
                                            # sets scale_label + µm/px preset (6.08 / 3.04)
    --um-per-px REAL                        # default: settings preset for --scale
    --engine NAME                           # default blood-pure; e.g. python:segment.py
                                            # (W9 decides the script) — recorded per run
    --tray TEXT                             # default: settings tray_label
    --cutoff-px REAL (=10) | --cutoff-um REAL
    --out DIR                               # overlay PNG + datasheet location
psd list [--grinder T] [--coffee T] [--processing T] [--frozen|--room-temp]
         [--setting T] [--since DATE] [--limit N=25] [--json]
psd show <id> [--json]                      # metadata + stats + QC, text only
psd compare <id> <id>… [--out DIR] [--no-kde] [--sweet-ref first|last]
psd compare --grinder T [--frozen] …        # filter-resolved selection (ids printed in output)
psd datasheet <id> [--out DIR] [--no-kde] [--svg] [--sweet LO,HI]
psd datasheet --compare <id> <id>… [--out DIR] [--no-kde] [--svg]
psd export <id> [--csv|--json] [--out FILE] # particles + metadata (backup/interop)
psd settings [--show] [--set key=value]…    # last-values, calibration presets, sweet factors
```

Flow notes:

- **Capture labelling is automatic, never prompted:** `psd add` records
  `source_filename`, byte size, SHA-256 and `capture_format` (from the file
  itself — POC input is JPEG via `image.inspect`, W3) plus
  `conversion_step='none'`; a future RAW/TIFF input would record its
  conversion there instead (§2). `--engine` likewise just labels which
  analysis produced the rows (pure Blood vs the §1.3-A′ Python sidecar);
  the sidecar, if used, is invoked by Blood and returns particle rows —
  Blood still validates and inserts (§1.3).
- **`psd add` is the whole pipeline in one transaction** (decode with raised
  pixel cap → segment → measure → stats → overlay PNG → insert, §2). On
  success it prints the new run id, the one-line summary (`#12 Dv50=720µm
  span=1.35 fines=5%* sweet=38% N=980 cutoff 61µm @1:2`, `*` = flag-attached
  when the 1:2 fines band is partial), QC flags if any, and
  `next: psd datasheet 12`. `N=0` ⇒ failure, nothing stored. `N<300` ⇒
  stored with `low_n` flag (W2 §5.6 floor is heuristic/**unverified** as a
  quality bar — stored and labelled, not refused; the user may add frames as
  more runs). Threshold segfaults etc. are W2/W3's problem; the data layer's
  contract stops at "numbers + particles in, one transaction out".
- **Defaults that make repeats one line:** second run on the same bag/grinder
  is `psd add IMG_2041.jpg --setting 13` (everything else remembered).
  `--frozen` repeats stick the same way. Changing bag = one `--coffee` flag.
- **Prompts:** only when a required metadata field has no flag and no
  remembered value *and* stdin is a tty: `Grinder [Niche Zero]:` style, Enter
  accepts the bracketed last value. Non-tty (scripts) ⇒ error naming the
  missing fields, exit ≠ 0. Interactive line-reading API in Blood stdio is
  **unverified** — spike item (§8); the flag-only path works regardless.
- **`psd compare` in terminal** prints the §4 delta table and banners;
  `--out` additionally writes the full datasheet. Explicit ids always win
  over filters if both given (filters ignored, noted in output).
- **`psd datasheet`** never re-analyses the photo; it reads the DB (§5).
  `--sweet LO,HI` recomputes the sweet-spot display from stored particles
  for this datasheet only (stored stat untouched) — the knob for "what if
  ±10%?" without touching history.
- **Errors** go to stderr, exit non-zero, and always name the remedy
  (`psd: no database at ./psd.db — run 'psd init'`).

---

## 7. Sources & Blood evidence

### Web (KDE / bandwidth — searched & scraped this session)

- **[S1]** R `stats` bandwidth docs (`bw.nrd0` = 0.9·min(sd, IQR/1.34)·n^(−1/5),
  Silverman 1986 eq. 3.31; coincident-quartile fallback):
  https://stat.ethz.ch/R-manual/R-devel/library/stats/html/bandwidth.html
  (fetched via TinyFish `fetch_content`).
- **[S2]** SciPy `gaussian_kde` docs (Scott/Silverman factors, `neff` for
  weighted data, "not the same as Silverman's rule of thumb", unimodal-best /
  bimodal-oversmoothing warning):
  https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.gaussian_kde.html
  (fetched via TinyFish `fetch_content`).
- **[S3]** Log-transform KDE for positive data (log-domain estimate, no
  negative support, no boundary bias; back-transform `f_X(x)=f_Y(log x)/x`):
  https://andrewthomasjones.com.au/logKDE (fetched) and
  https://joss.theoj.org/papers/10.21105/joss.00870.pdf (JOSS paper, search).
  Default there: Gaussian kernel + Silverman `nrd0` **on log-transformed data** —
  exactly §3.3's recipe.
- **[S4]** MATLAB `ksdensity` boundary correction: default is log-transform
  for positive support (1/x back-transform term):
  https://www.mathworks.com/help/stats/ksdensity.html (search result).
- **[S5]** Transformation-KDE background (log map, `t'(x)=1/x`, boundary bias
  O(h) without correction):
  https://egarpor.github.io/NP-EAFIT/dens-prac.html (search result).
- **[S6]** Truncated-KDE renormalisation practice (truncate to data range,
  renormalise to unit area): SAS DO Loop,
  https://blogs.sas.com/content/iml/2026/07/13/kde-positive.html (search result).
- Jones, Marron & Sheather (1996) / Silverman (1986) bandwidth discussion via
  *Statistical Science* review (search result):
  https://projecteuclid.org/journals/statistical-science/volume-19/issue-4/Density-Estimation/10.1214/088342304000000297.pdf

No source was found — in W1–W4 or this session's searches — for a standard
coffee "sweet spot" band; §3.2 is therefore **[proposed]**, pending user nod.

### Blood repo evidence paths (clone `/tmp/opencode/blood-inspect2`, tag v0.0.26)

- `pkg/sql/README.md`, `pkg/sql/package.blood`, `pkg/sql/migrate.blood`,
  `pkg/sql/db.blood` — interface, migrations, transactions.
- `pkg/sql/sqlite/README.md`, `pkg/sql/sqlite/package.blood`,
  `pkg/sql/sqlite/sqlite.blood` — `Open`/`Memory` layers, WAL,
  `synchronous=NORMAL` default and its power-loss caveat, clock stamping,
  `Sqlite.pragma_exec`, `wal_checkpoint`.
- `pkg/bsqlite/README.md`, `pkg/bsqlite/package.blood` — pure-Blood SQLite 3,
  supported/unsupported SQL list, WAL limits, stopped-clock warning,
  `pkg/bsqlite/compat/` (C-ABI shim, not needed by us).
- `std/sys/process.blood` — `std.sys.Process.run` (fallback option C).
- `std/crypto/sha256.blood` — `sha256`/`Sha256` for `image_sha256`.
- `pkg/csv/csv.blood`, `std/json.blood`, `pkg/md/README.md` — export formats;
  `pkg/md` parses, does not generate (datasheet text is ours).
- Real in-repo usage of the recommended stack:
  `bench/everyday/todobackend/{package.blood,main.blood}` —
  `Dep sql + sql.sqlite`, `provide { sql.sqlite.Open("todos.db", .{}) }`
  inside `provide { std.sys.Host }`, `sql.sqlite.Memory` in tests.
- Local annexes: `research/w4-statistics-coffee.md` (W4 §1, §3, §5, §6),
  `research/w3-blood-language.md` (W3 §2 feasibility table — note its DB
  blind spot, closed by §1 above), synthesis
  `research/particle-size-distribution-app.md` §5–§8 at `main`.

### Spike reproduction (this session, VERIFIED — §1.2)

Blood 0.0.26 toolchain → `blood new`, hand-add the two `Dep` lines + the
`bsqlite` `Grant` from §1.2, `blood pkg lock`, then a `main` that opens
`sql.sqlite.Open("spike.db", .{})` under `std.sys.Host`, sets
`synchronous=FULL`, creates/inserts/queries a `runs` table with bound
parameters. `sqlite3 spike.db "SELECT * FROM runs"` reads the rows back.
Throwaway project kept at `/tmp/opencode/w8-spike` (not committed).

---

## 8. Open decisions & unverified items

Needs the user:

1. **Sweet-spot definition (§3.2):** adopt `[0.80, 1.25] × Dv50` (volume)?
   Alternatives tabled there; switchable later at zero re-analysis cost.
2. **Frozen semantics:** assumed "beans frozen before grinding"
   (`coffee_frozen=1`). If the flag means something else (grounds frozen,
   frozen-then-warmed…), only the datasheet label changes.
3. **KDE always-on with histogram (§3.3)** vs a noise-triggered toggle —
   recommended always-on, `--no-kde` to hide.

Future work (explicitly not POC): espresso-range defaults/targets (1:1-primary
workflows, espresso Dv50 ~180–400 µm per W4's indicative compilations);
RAW/TIFF capture ingestion (conversion step recorded in §2 schema from day
one, pipeline support later — Blood RAW decode is missing per W3);
multi-frame merged runs (§2 `run_images` migration).

Needs a spike before implementation relies on it (all small):

4. `sql.migrate` + `sql.tx_write` bulk insert of ~15k particles/run on
   0.0.26: API shape is documented at the tag; ergonomics/perf **unverified**.
5. Chart text: does `pkg/image` have any text primitive? If not — bitmap
   font vs SVG-first datasheet (§5 decision).
6. Interactive stdin prompt (line read) in Blood stdio for §6's tty path —
   flag-only flow works without it.
7. `std.sys.Process.run` argv form — for both the `sqlite3`-CLI storage
   fallback (option C) and the Python sidecar (option A′, whose library/formats
   are W9's to choose) — signature verified at tag, call shape unverified.
   The sidecar exchange format proposed here (particle-rows CSV + QC counters)
   needs its own round-trip spike once W9 picks the engine.
8. `pkg/csv` write path end-to-end (W3 flagged adjacent-not-run) before
   `psd export --csv` is promised.

Explicitly out of scope here (owned by sibling workers): segmentation,
watershed, calibration measurement, EXIF, GUI, RAW/tethering, model fits
(lognormal/Rosin–Rammler — synthesis §11 step 14, behind its own gate).
