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

## B. Reported by the dataset authors in `overview.csv` (copy fetched from Zenodo; md5 NOT verified — to be re-checked by the audit)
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

## E. Still unverified (must come from the actual downloaded files or papers)
- Folder and file names inside Raw.zip / Preprocessed.zip, and how files map to SENSOR numbers.
- Actual relocation times of Sensors 1 and 2 (not in the action log).
- Which fixed sensor best represents room air for the physics boundary condition.
- Whether any experimental threshold produces genuine excursion events.

## Assumptions
- Thresholds in `configs/audit.json` are exploratory, not safety limits.
- DHT22 physical range (-40 to 80 °C, 0–100 %RH) is an approximate datasheet range, to be checked against the datasheet.

## Limitations
Timestamps are naive logger times; no clock-drift check is possible from the files alone.
