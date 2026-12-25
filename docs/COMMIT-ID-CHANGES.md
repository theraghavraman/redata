# Commit ID changes, 26 December 2026

The history of this repository was rewritten once to update the author details stored in its commits. No file, commit message, author name or date changed, but most commits now have a new ID.

Some reports and benchmark results quote the old IDs. Use this table to find the same commit in the current history. Each pair has identical files (the same Git tree).

| Date | Old ID, as quoted | Current ID | Commit |
|---|---|---|---|
| 2026-10-12 | `8d73fa1` | [`fbf1c48`](https://github.com/theraghavraman/redata/commit/fbf1c4834403efebd71d0b0cd43c82c2337d883b) | fix: match injected engine configuration token |
| 2026-10-12 | `32fe7af` | [`ba95108`](https://github.com/theraghavraman/redata/commit/ba951087a099f867b37c67b07ba44c974224f861) | ci: benchmark local engine with one million rows |
| 2026-10-12 | `27e1126` | [`8026c7c`](https://github.com/theraghavraman/redata/commit/8026c7c1c99a8cf8e4608a2cba9c0280d3665d73) | ci: add ten-million-row local-engine stress run |
| 2026-10-12 | `efaf0aa` | [`642b217`](https://github.com/theraghavraman/redata/commit/642b21756fa1410f44cd67806668835f969847f7) | ci: test ten-million-row ten-column dataset |
| 2026-10-12 | `b3714c1` | [`686c3bc`](https://github.com/theraghavraman/redata/commit/686c3bc4012a0cdda0dbe7da4a7b29bc19ee0946) | fix: sample engine RSS through query and pagination checks |
| 2026-10-12 | `e92a050` | [`1262ef5`](https://github.com/theraghavraman/redata/commit/1262ef50a27d59e82cee2911f3ec9b13b23ff665) | test: verify grouped aggregate and read-only SQL behavior |
| 2026-10-12 | `542b0af` | [`e7ee43a`](https://github.com/theraghavraman/redata/commit/e7ee43a960118900f555c0d0c5abe6bfa93ca8a3) | test: verify local engine rejects unapproved host headers |
| 2026-10-12 | `93ffee2` | [`7d8bc94`](https://github.com/theraghavraman/redata/commit/7d8bc940791bffe477736b0f17f3ff5c1ecca751) | fix: report malformed JSON imports as user errors |
| 2026-10-12 | `1924949` | [`245da48`](https://github.com/theraghavraman/redata/commit/245da485ede087bc22edba3d1ef7fb7716e91c8b) | docs: clarify pymssql LGPL version normalization |
| 2026-10-12 | `81b311d` | [`c70993b`](https://github.com/theraghavraman/redata/commit/c70993baa37b36c530a5de043628130faecdac0d) | docs: add ReData v0.1.0 DOI details to README |
| 2026-10-12 | `206d69a` | [`33774c5`](https://github.com/theraghavraman/redata/commit/33774c5277be3273c58ff6ac423c3c716a6f657a) | Release candidate v0.2.0-rc.1: audited browser reliability fixes |
| 2026-11-13 | `5876266` | [`980c305`](https://github.com/theraghavraman/redata/commit/980c30589e712e21c3eb2c73b5bff45b351654e0) | Widen staging columns whenever a cast would change a value; add sync b |

## Where the old IDs are quoted

- [benchmarks/README.md](../benchmarks/README.md): `8d73fa1`, `32fe7af`, `27e1126`, `efaf0aa`, `b3714c1`, `e92a050`
- [benchmarks/RESULTS.md](../benchmarks/RESULTS.md): `8d73fa1`, `32fe7af`, `27e1126`, `efaf0aa`, `b3714c1`, `e92a050`, `5876266`
- [benchmarks/results/ci-repeat-1m-b3714c1.json](../benchmarks/results/ci-repeat-1m-b3714c1.json): `b3714c1`
- [benchmarks/results/ci-repeat-1m-e92a050.json](../benchmarks/results/ci-repeat-1m-e92a050.json): `e92a050`
- [benchmarks/results/ci-smoke-100k-8d73fa1.json](../benchmarks/results/ci-smoke-100k-8d73fa1.json): `8d73fa1`
- [benchmarks/results/ci-smoke-10m-10col-efaf0aa.json](../benchmarks/results/ci-smoke-10m-10col-efaf0aa.json): `efaf0aa`
- [benchmarks/results/ci-smoke-10m-27e1126.json](../benchmarks/results/ci-smoke-10m-27e1126.json): `27e1126`
- [benchmarks/results/ci-smoke-1m-32fe7af.json](../benchmarks/results/ci-smoke-1m-32fe7af.json): `32fe7af`
- [benchmarks/results/local-sync-10m-5876266.json](../benchmarks/results/local-sync-10m-5876266.json): `5876266`
- [benchmarks/results/local-sync-1m-5876266.json](../benchmarks/results/local-sync-1m-5876266.json): `5876266`
- [docs/AUDIT-2026-10-12.md](AUDIT-2026-10-12.md): `81b311d`, `206d69a`
- [docs/CLAIMS_AND_EVIDENCE.md](CLAIMS_AND_EVIDENCE.md): `8d73fa1`, `32fe7af`, `27e1126`, `efaf0aa`, `542b0af`, `93ffee2`
- [docs/TECHNICAL_REPORT_DRAFT.md](TECHNICAL_REPORT_DRAFT.md): `8d73fa1`, `32fe7af`, `27e1126`, `efaf0aa`, `b3714c1`, `e92a050`
- [docs/audits/v0.1.0-post-release-audit.md](audits/v0.1.0-post-release-audit.md): `1924949`

## Reproducing a result

Check out the current ID from the table, for example:

```bash
git checkout fbf1c48
```

The tags `v0.1.0` and `v0.1.1` point to the matching commits in the current history.
