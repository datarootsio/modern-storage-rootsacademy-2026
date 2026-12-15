# Capstone — model answers

> **Facilitator notes.** Share these only after the pitches. These are *defensible* answers,
> not the only ones. Where a reasonable group could land somewhere else, that's flagged under
> **Where groups disagree**. If a group lands somewhere else and explains the cost of their
> choice, that's a good answer.

---

## Case A — Ledgerline (CDC from 40 databases, Trino + Flink + Spark)

**Architecture:** lakehouse
**Table format:** Apache Iceberg

- **Workload fit:** CDC is mostly updates to existing rows, so the table needs row-level
  updates and deletes, applied as `MERGE`s keyed on the source primary key. Iceberg v2 does that
  with delete files (merge-on-read), and its manifest statistics let Trino skip files without
  listing 40 TB of storage.
- **Ecosystem:** Trino, Flink and Spark all have mature Iceberg support for both reading *and*
  writing. That matters, because Flink is a writer here, not just a reader. Six engineers is
  enough to run it.
- **Interoperability:** this is the whole ask. One copy, three engines, nobody changes tools.
  A shared Iceberg REST catalog gives all three the same table names and the same current
  version. A fourth engine later only needs Iceberg support, not an export.

**First pain they hit:** small files and compaction. 8 million updates a day, written as
frequent small commits, produce thousands of tiny data and delete files. Reads get slower
every day until someone schedules compaction and snapshot expiry (Iceberg's equivalent of
Delta's `VACUUM`, from Exercise 2). A close second is **choosing the catalog**: three engines
can only share a table if they all point at the same catalog (Exercise 2's third layer), and
that's an organisational decision as much as a technical one.

**What it costs them:**
- Running and governing a shared catalog.
- A maintenance job (compaction, expiry) that someone owns.
- Migrating three teams off their own copies. That's a people project: the "copies disagree"
  meeting turns into a "which version is right" migration.

**Where groups disagree:**
- **Hudi** is a fair pick. It was built for CDC upserts, and its record keys map directly onto
  the database primary keys. The counter-argument is Trino and Flink write maturity.
- **Delta + UniForm** (Delta writing Iceberg metadata too) is defensible if Spark is the main
  writer.

---

## Case B — Northwind Supply (Databricks-only, two engineers)

**Architecture:** lakehouse, the one they already have
**Table format:** Delta Lake (Databricks' default). Don't switch.

- **Workload fit:** BI dashboards and two ML models on 900 GB growing slowly. Any of the three
  formats handles this easily. Nothing in the workload asks for a change.
- **Ecosystem:** everything is on Databricks, where Delta is the native, best-supported and
  most automated format. With two engineers who also do ingestion and on-call, the cost that
  matters is operational, and the default format is the one that costs least to run.
- **Interoperability:** they are *already* on an open format. Delta is Parquet plus an open
  log (Exercise 3), and readable by many engines including DuckDB, as you've been doing all
  day. If an Iceberg reader ever shows up, Delta UniForm can publish Iceberg metadata for the
  same tables without a migration.

**First pain they hit:** probably not the format. It's the team's capacity: on-call, ingestion
and stakeholder requests compete with platform work. If one technical pain comes first, it's
the one from Exercise 4: a bad upstream batch reaching a dashboard because there's no quality
check between layers.

**What it costs them:** accepting that the real lock-in is the **platform**, not the format:
- the catalog (permissions, lineage),
- the notebooks and jobs,
- the managed optimisation features.

That's a fair trade for a two-person team. Name it, so it's a choice rather than an accident.

**Where groups disagree:** some groups will argue for a plain cloud **warehouse** (simpler,
smaller). That's reasonable on day one, but they've been on Databricks for two years and nobody
is revisiting it. A migration is the most expensive thing they could do, and it would solve a
problem they don't have.

---

## Case C — Kitewatch (4,000 record updates/second, sub-minute freshness)

**Architecture:** lakehouse fed by streaming (Kafka → Spark Structured Streaming)
**Table format:** Apache Hudi, `MERGE_ON_READ`. Or Delta / Iceberg with merge-on-read
enabled (deletion vectors / v2 delete files) if the team prefers them.

- **Workload fit:** the data is "current state of 50,000 vehicles" with a constant stream of
  small updates. The nightly batch rewrite was copy-on-write at its worst: rewrite everything
  to change a little. Merge-on-read writes small change logs every few seconds and compacts in
  the background, which is the only way to keep up with 4,000 updates per second *and* stay
  under a minute.
- **Ecosystem:** the team knows Spark and Kafka. Hudi, Delta and Iceberg all have Spark
  streaming writers, so the format doesn't force a new tool.
- **Interoperability:** dashboards need fast "current state" reads. The 30-day history query
  is time travel or a separate append-only history table (the Bronze idea from Exercise 4: keep
  every position report as it arrived, and keep "current state" as a Silver table built from
  it).

**First pain they hit:** compaction, and the read/write trade-off behind it. Merge-on-read
makes writes cheap by making reads do the merging. If compaction falls behind, the
"current state" dashboard gets slower and slower. It's the `MERGE` cost from Exercise 4,
showing up 4,000 times a second.

**What it costs them:**
- A streaming pipeline that runs 24/7, so on-call for real.
- Compaction tuning.
- Accepting that "within a minute" means the dashboard is up to a minute old.

**Where groups disagree:**
- Some groups will say "not a lakehouse at all: a key-value or time-series database for current
  state, plus a lake for history". That's a strong answer, and worth praising: it challenges
  the assumption that one store must do both.
- Others pick Delta or Iceberg with merge-on-read. That's defensible now that both support it.
  The gap with Hudi has narrowed.

---

## One last question — what did the brief not tell you?

A few good answers to listen for, with how they'd change the call:

- **A: Are the 40 databases' schemas the same?** If every market's schema has drifted
  differently, schema evolution and conformance in Silver become the hardest part. The format
  matters less than the modelling.
- **A and C: What's the latency budget, really?** "Real-time" that turns out to mean "every 15
  minutes" makes micro-batch `MERGE` on any format fine, and the format choice nearly
  disappears.
- **B: Is any non-Databricks consumer coming?** A partner, a Trino team or a cheaper BI engine
  turns "don't worry" into "turn on UniForm and pick a catalog that others can read".
- **All: Who owns data quality upstream?** Every case's first real outage will look like
  Exercise 4's day 3. The answer decides where the checks go.
- **All: Cloud, region and compliance constraints.** Data residency rules for a payments company
  (A) can decide the catalog and storage layout before any format discussion starts.
