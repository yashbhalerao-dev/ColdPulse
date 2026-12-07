# v0.1 Audit Review (completes the "TEAM TO COMPLETE" list)

Source: `docs/DATASET_AUDIT_REPORT.md` (generated 2026-12-07, commit d0627b9). All 8 Zenodo files matched their md5.

| Open item | Resolution | Evidence |
|---|---|---|
| Sensor roles / placement | SENSOR01–02 movable (water crates); SENSOR03–09 fixed; SENSOR07 at lower level in the middle of the room | Journal article DOI 10.3390/jsan14050102. File names `SENSORnn` match the article's sensor numbers: gap/start/end times in `overview.csv` for sensors 1, 3, 4, 5, 9 equal the article's stated times |
| Door vs. sensor-move events | The action log has **no sensor-move rows** (Begin, Door opened/closed, Products in/out, End only) | audit: 127 rows, 6 action labels |
| Meaning of Start/End | Door rows form contiguous state intervals (98 of 99 consecutive same-day pairs: End = next Start). Treated as: "Door opened" = door open during [Start, End). Not yet confirmed by the data paper | computed from the verified file; see RESEARCH_NOTES |
| Target | PRIMARY SENSOR07 (217.894 h, 156 885 readings, 0 gaps). Secondary SENSOR02 (complete, large variation; movable water-crate sensor per article). Comparison SENSOR08. Excluded: 03, 05, 09 (coverage 53.8 % / 19.8–20.8 % of the common window) | team decision 2026-12-07 + audit coverage table |
| Thresholds | All sensors have minima of 4.8–9.0 °C, so 2 °C and 4 °C are exceeded all the time (one "event" covering the whole record). SENSOR07: 6 °C almost always exceeded (min 6.0); 8 °C and 10 °C give genuine up-crossings (16 and 41 events in the raw audit). SENSOR08 never drops below 9.0 °C | audit threshold tables; recomputed at 1 min in v0.2 |
| Preprocessed files | Aligned to 2024-09-02 09:35:25 – 2024-09-11 11:24:55 (156 835 rows), NaN where no reading; `Length` in overview.csv equals the non-NaN counts. v0.2 cross-checks values against raw | audit "preprocessed" section |
| Unusual high temperatures | SENSOR01/02 maxima 42.2 / 38.7 °C vs fixed sensors <= 22.8 °C; consistent with movable sensors being out of the cold room, but **no relocation log exists**. Kept in the data; v0.2 describes them as data-inferred segments only | audit + article |
| Paper read / gap | See `docs/RESEARCH_GAP.md` | |
