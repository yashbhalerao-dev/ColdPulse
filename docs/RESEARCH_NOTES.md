# Research Notes

## Verified facts (from the Zenodo record page, snapshot 2026-11-21)
- Title: *Temperature and Humidity Time Series of Cold Storage Room Monitoring*; DOI 10.5281/zenodo.15130001; version v1; CC BY 4.0.
- Creators: Henrichs, Stoll, Krupitzer (University of Hohenheim).
- 9 DHT22 sensors logged by Arduino-based loggers; sketch states a 5 s sampling rate.
- Raw files: semicolon-separated `date` (dd.mm.yyyy), `time` (HH:MM:SS), `temperature`, `humidity`; may contain multiple headers.
- Preprocessed files: headers removed, series aligned to equal length by filling missing values with NaN.
- `experiment_actions.csv` logs door openings and sensor movements; `overview.csv` summarises the dataset.
- Described by DOI 10.1109/ACSOS-C66519.2025.00033; listed as source of journal article DOI 10.3390/jsan14050102.
- Total size 11.2 MB; the record page lists the md5 values stored in `configs/dataset.json`.

## NOT yet verified (must come from the actual files / papers)
- Which logger is fixed vs. movable, and which is a water-crate proxy (the blueprint's "7 fixed + 2 movable" is unconfirmed).
- Action labels, timestamps and number of door-opening events; whether any threshold crossing occurs.
- Continuous data availability for any candidate target.
- Content of DOI 10.3390/jsan14050102 and its overlap with ColdPulse (no novelty claim until read).

## Assumptions
- Thresholds in `configs/audit.json` are exploratory, not safety limits.
- DHT22 physical range (-40 to 80 °C, 0–100 %RH) is an approximate datasheet range, to be checked against the datasheet.

## Limitations
Timestamps are naive logger times; no clock-drift check is possible from the files alone.
