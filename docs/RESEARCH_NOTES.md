# Research Notes

Every statement below is tagged with where it comes from. Nothing here is a modelling decision yet.

## A. Verified directly from a dataset file
**`experiment_actions.csv`** — text fetched from Zenodo and re-assembled; the re-assembled file (CRLF line endings) has md5
`63507fe89c3ff8047baba0d279735a93`, identical to the md5 Zenodo lists, so the content is byte-exact.
- Layout: `Date;Action;Start Time;End Time` (ISO date `YYYY-MM-DD`, `HH:MM:SS`), 127 data rows.
- Span: 2024-09-02 09:45:00 (`Begin`) to 2024-09-11 11:22:00 (`End`). Actions exist on 8 distinct days (none on 7–8 Sept).
- Row counts: `Door opened` 56, `Door closed` 51, `Products in` 9, `Products out` 9, `Begin` 1, `End` 1.
- `Door opened` rows have a Start→End interval of 1 to 30 min (median 15 min).
- **There are no sensor-movement rows in this file**, even though the Zenodo description says it logs "door openings and sensor movements".
  Sensor relocation times therefore cannot be read from it.
- How each row's Start/End maps to the physical door state is not documented in the file; confirm from the papers before using it.

## B. Reported by the dataset authors in `overview.csv` (file md5 verified by the real audit; values below match the audit's own measurements)
Column names are `SENSOR01`…`SENSOR09`. Rows at 5 s sampling:
SENSOR02/06/07/08 = 156 835 (complete record); SENSOR01 = 155 869; SENSOR04 = 151 168; SENSOR03 = 84 444; SENSOR05 = 31 101; SENSOR09 = 32 700.

| Sensor | T min | T max | T mean | T std |
|---|---|---|---|---|
| 01 | 5.3 | 42.2 | 11.34 | 5.77 |
| 02 | 5.8 | 38.7 | 11.93 | 6.42 |
| 03 | 4.8 | 12.3 | 6.54 | 1.44 |
| 04 | 5.6 | 21.9 | 8.36 | 2.16 |
| 05 | 6.9 | 13.3 | 8.24 | 1.26 |
| 06 | 5.1 | 22.1 | 7.79 | 2.16 |
| 07 | 6.0 | 22.8 | 8.53 | 2.11 |
| 08 | 9.0 | 22.3 | 11.69 | 2.09 |
| 09 | 5.4 | 12.7 | 7.32 | 1.61 |

## C. Reported in the open-access journal article (Henrichs, Jox, Schweizer, Krupitzer, J. Sens. Actuator Netw. 2025, 14(5), 102, DOI 10.3390/jsan14050102)
- Nine sensors: **Sensors 3–9 permanently installed** in the cold storage; **Sensors 1 and 2 are movable**, embedded in water
  crates (simulating food packages) and brought in and out of the cooling storage several times. The room door was also
  opened occasionally. Figure 1 of the article shows the placement (not yet inspected by us).
- Sensor 7 was placed at a lower level in the middle of the cold storage.
- Stated data gaps: Sensor 1 interrupted on 9 Sept 07:04:15–08:24:40; Sensor 3 recorded only from 6 Sept 14:08:00 to 11 Sept 11:25:00;
  Sensor 4 ended 11 Sept 03:32:45; Sensor 5 started 9 Sept 16:13:15; Sensor 9 started 9 Sept 14:00:00.
- The article studies sampling-rate adaptation for critical-event detection with retrospective (non-predictive) methods. It does
  not propose temperature forecasting, but a proper literature search is still required before any novelty statement.

## D. Implications (observations, not decisions)
- Sensors 1 and 2 are the only water-crate (thermal-mass proxy) sensors. Their maxima of 42.2 °C / 38.7 °C are consistent with
  periods outside the cold room. During such periods the surrounding temperature is not measured, which matters for the
  Newton's-cooling boundary condition.
- Sensor means range from 6.5 to 11.9 °C, so no single threshold such as 8 °C describes all sensors; thresholds stay experimental.
- Sensors 5 and 9 have under two days of data; Sensor 3 under five.

## D2. Verified by the real audit (2026-12-07, all 8 file md5 matched)
- Raw logger files are `SENSOR01.csv`…`SENSOR09.csv` (preprocessed: `SENSORnn_preprocessed.csv`), all on a regular 5 s lattice;
  every sensor without a gap has median/p95/max interval 5 s. Gaps: SENSOR01 4835 s on 2024-09-09 (07:04:10–08:24:45);
  SENSOR03 362 295 s (2024-09-02 → 09-06 14:08).
- SENSOR07: 2024-09-02 09:33:30 → 09-11 11:27:10, 217.894 h, 156 885 readings, no gaps, T 6.0–22.8 °C (median 7.5), RH 53.5–99.9 %.
- Preprocessed files cover 2024-09-02 09:35:25 → 09-11 11:24:55 (156 835 rows) with NaN where there is no reading.
- No temperature outside the DHT22 range and no unparseable readings in any file.
- All sensors have minima 4.8–9.0 °C: 2 °C and 4 °C thresholds are always exceeded.
- Door rows in the action log form contiguous intervals (98 of 99 consecutive same-day pairs chain End -> next Start);
  56 door-open rows per 8 days, 40–180 open-minutes per day.

## D3. Verified by the real v0.2 run (reproduced independently on 2026-12-07)
- The authors' preprocessed files contain no value without a raw counterpart and no differing value for any sensor (cross-check): they are the raw data trimmed to
  2024-09-02 09:35:25 - 2024-09-11 11:24:55 and padded with NaN; nothing is imputed.
- Split sizes at 1 min: train 7812, validation 2554, test 2584 origins; door-disturbance origins 1332 / 268 / 184. The test split therefore contains only a few door openings.
- SENSOR01 and SENSOR02 show long data-inferred out-of-room periods at about 22 degC (e.g. 2024-09-09 16:20 -> 09-10 08:16 and 09-10 13:20 -> 09-11 09:08 for SENSOR02),
  i.e. most of SENSOR02's test split.
- Thresholds on SENSOR07 (1 min): 2 and 4 degC always exceeded; 6 degC exceeded 100 % of the time (2 crossings); 8 degC 46.7 % of time (21 crossings, 11 lasting >= 5 min);
  10 degC 26.0 % (40 crossings, 36 lasting >= 5 min).

## D4. v0.3 physics findings
See `docs/PHYSICS_MODEL_REPORT.md`: plain Newton cooling toward other room sensors does not beat persistence for the fixed air sensors; door-forced physics reduces error in door-open periods.

## E. Still unverified (must come from the actual downloaded files or papers)
- Actual relocation times of Sensors 1 and 2 (not in the action log).
- Which fixed sensor best represents room air for the physics boundary condition.
- Meaning of the action-log Start/End times (structure observed, documentation not yet found).

## Assumptions
- Thresholds in `configs/audit.json` are exploratory, not safety limits.
- DHT22 physical range (-40 to 80 °C, 0–100 %RH) is an approximate datasheet range, to be checked against the datasheet.

## Limitations
Timestamps are naive logger times; no clock-drift check is possible from the files alone.
