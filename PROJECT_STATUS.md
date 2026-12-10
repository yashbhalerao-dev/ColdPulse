# Project Status

**ColdPulse — current version: v0.5 complete, v0.6 in progress. Overall: about 60 %.**

| v0.1 audit | v0.2 preprocessing | v0.3 physics | v0.4 models | v0.5 evaluation | v0.6 app | v0.7 testing | v0.8 deployment | v0.9 release |
|---|---|---|---|---|---|---|---|---|
| done | done | done | done | done | in progress | pending | pending | pending |

- Tests: 70 passing as of v0.5; 3 new replay tests pass (the older 70 were not re-run in the v0.6 part 1 session).
- Key finding so far: door-aware residual learning beats persistence (established at 15 min); the physical prior gives no consistent benefit (see `docs/MODEL_EVALUATION_REPORT.md`).
- Handover instructions: `CONTINUATION_LOG.md` (not yet updated for v0.6; read the note below).

## Handover note, 2026-12-10 (v0.6 part 1)
- Done: `src/coldpulse/app/replay.py`, `app/streamlit_app.py` (one page, persistence forecast only), `tests/test_replay.py`. Smoke-run on real SENSOR07 raw data with Streamlit AppTest, no exceptions.
- Next: plug v0.4 models and causal features into `assess(forecast=...)` with a forecast horizon; remaining pages; add `streamlit` to requirements; run full test suite.
- Check: the new loader read 156,885 rows for SENSOR07; the log records 156,835. Compare with the repo loader and reuse it if they differ.
