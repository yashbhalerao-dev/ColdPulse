# Dataset Audit Report (v0.1)

> **Auto-generated** by `python scripts/run_audit.py` from the real downloaded data. Numbers below are measured, not estimated. Sections marked **TEAM TO COMPLETE** need human judgement.

## 1. Provenance

- Dataset: *Temperature and Humidity Time Series of Cold Storage Room Monitoring* — https://zenodo.org/records/15130001 (DOI 10.5281/zenodo.15130001, v1)
- Creators: Henrichs, Elia (University of Hohenheim); Stoll, Florian (University of Hohenheim); Krupitzer, Christian (University of Hohenheim)
- Licence: CC-BY-4.0 (Creative Commons Attribution 4.0 International) — attribution required
- Audit run (UTC): 2026-12-07T05:05:55+00:00 | ColdPulse commit: `d0627b9` | Python 3.12.10 | pandas 3.1.2 | numpy 2.5.5
- File integrity (md5 of files present vs. `configs/dataset.json`):

| file | present | md5_matches_config |
|---|---|---|
| Raw.zip | True | True |
| Preprocessed.zip | True | True |
| experiment_actions.csv | True | True |
| overview.csv | True | True |
| DataPreprocessing.ipynb | True | True |
| DataPreliminaryAnalysis.ipynb | True | True |
| temphum_logger.ino | True | True |
| Arduino_setup_sketch_v1.png | True | True |

## 2. Audit settings

```json
{
  "nominal_sampling_s": 5,
  "gap_threshold_s": 15,
  "segment_break_s": 60,
  "physical_range": {
    "temperature_c": [
      -40.0,
      80.0
    ],
    "humidity_pct": [
      0.0,
      100.0
    ],
    "_note": "Approximate DHT22 specified measuring range. Verify against the DHT22 datasheet. Used only to flag impossible readings."
  },
  "experimental_thresholds_c": [
    2.0,
    4.0,
    6.0,
    8.0,
    10.0
  ],
  "min_crossing_duration_s": 60,
  "sources": [
    "raw",
    "preprocessed"
  ]
}
```

Nominal sampling (5 s) is taken from the dataset record; thresholds are **experimental** exploration values, not safety limits.

## Source: `raw` (9 logger files)

### Parsing statistics

| sensor | total_lines | header_lines | blank_lines | rows_without_timestamp | malformed_lines | rows_loaded | timestamp_unparseable | temperature_unparseable | humidity_unparseable |
|---|---|---|---|---|---|---|---|---|---|
| SENSOR01 | 156021 | 2 | 0 | 0 | 0 | 156019 | 0 | 0 | 0 |
| SENSOR02 | 156981 | 1 | 0 | 0 | 0 | 156980 | 0 | 0 | 0 |
| SENSOR03 | 84454 | 4 | 0 | 0 | 0 | 84450 | 0 | 0 | 0 |
| SENSOR04 | 151249 | 1 | 0 | 0 | 0 | 151248 | 0 | 0 | 0 |
| SENSOR05 | 31147 | 1 | 0 | 0 | 0 | 31146 | 0 | 0 | 0 |
| SENSOR06 | 156888 | 1 | 0 | 0 | 0 | 156887 | 0 | 0 | 0 |
| SENSOR07 | 156886 | 1 | 0 | 0 | 0 | 156885 | 0 | 0 | 0 |
| SENSOR08 | 156864 | 1 | 0 | 0 | 0 | 156863 | 0 | 0 | 0 |
| SENSOR09 | 32718 | 1 | 0 | 0 | 0 | 32717 | 0 | 0 | 0 |

### Coverage and sampling

| sensor | first_timestamp | last_timestamp | span_h | rows | coverage_fraction | timestamp_duplicates | timestamp_out_of_order | interval_median_s | interval_p95_s | interval_max_s | n_gaps | total_gap_h | longest_gap_s | longest_segment_h |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| SENSOR01 | 2024-09-02 09:26:30 | 2024-09-11 11:28:30 | 218.033 | 156019 | 0.994 | 0 | 0 | 5.000 | 5.000 | 4835.000 | 1 | 1.343 | 4835.000 | 165.628 |
| SENSOR02 | 2024-09-02 09:26:20 | 2024-09-11 11:27:55 | 218.026 | 156980 | 1.000 | 0 | 0 | 5.000 | 5.000 | 5.000 | 0 | 0.000 | 0.000 | 218.026 |
| SENSOR03 | 2024-09-02 09:27:50 | 2024-09-11 11:24:55 | 217.951 | 84450 | 0.538 | 0 | 0 | 5.000 | 5.000 | 362295.000 | 2 | 100.664 | 362295.000 | 117.282 |
| SENSOR04 | 2024-09-02 09:28:45 | 2024-09-11 03:32:40 | 210.065 | 151248 | 1.000 | 0 | 0 | 5.000 | 5.000 | 5.000 | 0 | 0.000 | 0.000 | 210.065 |
| SENSOR05 | 2024-09-09 16:13:15 | 2024-09-11 11:28:40 | 43.257 | 31146 | 1.000 | 0 | 0 | 5.000 | 5.000 | 5.000 | 0 | 0.000 | 0.000 | 43.257 |
| SENSOR06 | 2024-09-02 09:31:55 | 2024-09-11 11:25:45 | 217.897 | 156887 | 1.000 | 0 | 0 | 5.000 | 5.000 | 5.000 | 0 | 0.000 | 0.000 | 217.897 |
| SENSOR07 | 2024-09-02 09:33:30 | 2024-09-11 11:27:10 | 217.894 | 156885 | 1.000 | 0 | 0 | 5.000 | 5.000 | 5.000 | 0 | 0.000 | 0.000 | 217.894 |
| SENSOR08 | 2024-09-02 09:35:25 | 2024-09-11 11:27:15 | 217.864 | 156863 | 1.000 | 0 | 0 | 5.000 | 5.000 | 5.000 | 0 | 0.000 | 0.000 | 217.864 |
| SENSOR09 | 2024-09-09 14:00:00 | 2024-09-11 11:26:20 | 45.439 | 32717 | 1.000 | 0 | 0 | 5.000 | 5.000 | 5.000 | 0 | 0.000 | 0.000 | 45.439 |

### Temperature (°C, readings inside physical range)

| sensor | temp_valid | temp_nan | temp_out_of_range | temp_min | temp_p01 | temp_median | temp_mean | temp_p99 | temp_max | temp_std |
|---|---|---|---|---|---|---|---|---|---|---|
| SENSOR01 | 156019 | 0 | 0 | 5.300 | 5.700 | 9.400 | 11.345 | 22.600 | 42.200 | 5.777 |
| SENSOR02 | 156980 | 0 | 0 | 5.800 | 6.200 | 9.300 | 11.941 | 32.700 | 38.700 | 6.422 |
| SENSOR03 | 84450 | 0 | 0 | 4.800 | 5.200 | 6.000 | 6.545 | 11.500 | 21.200 | 1.443 |
| SENSOR04 | 151248 | 0 | 0 | 5.600 | 5.900 | 7.400 | 8.366 | 13.600 | 22.000 | 2.185 |
| SENSOR05 | 31146 | 0 | 0 | 6.900 | 7.000 | 7.700 | 8.242 | 12.700 | 13.300 | 1.263 |
| SENSOR06 | 156887 | 0 | 0 | 5.100 | 5.500 | 6.700 | 7.798 | 13.100 | 22.500 | 2.169 |
| SENSOR07 | 156885 | 0 | 0 | 6.000 | 6.300 | 7.500 | 8.536 | 13.800 | 22.800 | 2.118 |
| SENSOR08 | 156863 | 0 | 0 | 9.000 | 9.300 | 10.800 | 11.685 | 16.900 | 22.300 | 2.086 |
| SENSOR09 | 32717 | 0 | 0 | 5.400 | 5.700 | 6.600 | 7.320 | 12.300 | 12.700 | 1.614 |

### Humidity (%RH, readings inside physical range)

| sensor | hum_valid | hum_nan | hum_out_of_range | hum_min | hum_median | hum_mean | hum_max | hum_std |
|---|---|---|---|---|---|---|---|---|
| SENSOR01 | 156019 | 0 | 0 | 26.100 | 77.000 | 75.237 | 99.900 | 11.089 |
| SENSOR02 | 156980 | 0 | 0 | 28.000 | 76.000 | 74.366 | 99.900 | 12.227 |
| SENSOR03 | 84450 | 0 | 0 | 67.000 | 87.800 | 87.262 | 99.900 | 5.215 |
| SENSOR04 | 151248 | 0 | 0 | 53.900 | 78.900 | 79.067 | 99.900 | 7.595 |
| SENSOR05 | 31146 | 0 | 0 | 52.400 | 70.300 | 70.319 | 99.900 | 5.195 |
| SENSOR06 | 156887 | 0 | 0 | 53.700 | 79.200 | 79.603 | 99.900 | 8.335 |
| SENSOR07 | 156885 | 0 | 0 | 53.500 | 83.500 | 83.059 | 99.900 | 8.127 |
| SENSOR08 | 156863 | 0 | 0 | 41.200 | 63.400 | 63.821 | 91.300 | 6.489 |
| SENSOR09 | 32717 | 0 | 0 | 55.600 | 78.400 | 78.229 | 99.900 | 6.936 |

### Ten longest gaps across all loggers

| sensor | gap_start | gap_end | duration_s | approx_missing_samples |
|---|---|---|---|---|
| SENSOR03 | 2024-09-02 09:29:45 | 2024-09-06 14:08:00 | 362295.000 | 72458 |
| SENSOR01 | 2024-09-09 07:04:10 | 2024-09-09 08:24:45 | 4835.000 | 966 |
| SENSOR03 | 2024-09-02 09:27:55 | 2024-09-02 09:29:30 | 95.000 | 18 |

### Exploratory threshold crossings (EXPERIMENTAL thresholds)

| sensor | threshold_c | events | total_h | max_peak_c |
|---|---|---|---|---|
| SENSOR01 | 2.000 | 2 | 216.690 | 42.200 |
| SENSOR01 | 4.000 | 2 | 216.690 | 42.200 |
| SENSOR01 | 6.000 | 60 | 207.567 | 42.200 |
| SENSOR01 | 8.000 | 11 | 130.040 | 42.200 |
| SENSOR01 | 10.000 | 47 | 96.532 | 42.200 |
| SENSOR02 | 2.000 | 1 | 218.026 | 38.700 |
| SENSOR02 | 4.000 | 1 | 218.026 | 38.700 |
| SENSOR02 | 6.000 | 5 | 217.315 | 38.700 |
| SENSOR02 | 8.000 | 21 | 133.171 | 38.700 |
| SENSOR02 | 10.000 | 25 | 95.215 | 38.700 |
| SENSOR03 | 2.000 | 1 | 117.282 | 12.300 |
| SENSOR03 | 4.000 | 1 | 117.282 | 12.300 |
| SENSOR03 | 6.000 | 228 | 53.542 | 12.300 |
| SENSOR03 | 8.000 | 19 | 16.293 | 12.300 |
| SENSOR03 | 10.000 | 14 | 5.656 | 12.300 |
| SENSOR04 | 2.000 | 1 | 210.065 | 22.000 |
| SENSOR04 | 4.000 | 1 | 210.065 | 22.000 |
| SENSOR04 | 6.000 | 20 | 205.149 | 22.000 |
| SENSOR04 | 8.000 | 9 | 97.754 | 22.000 |
| SENSOR04 | 10.000 | 32 | 50.582 | 22.000 |
| SENSOR05 | 2.000 | 1 | 43.257 | 13.300 |
| SENSOR05 | 4.000 | 1 | 43.257 | 13.300 |
| SENSOR05 | 6.000 | 1 | 43.257 | 13.300 |
| SENSOR05 | 8.000 | 13 | 14.999 | 13.300 |
| SENSOR05 | 10.000 | 6 | 4.397 | 13.300 |
| SENSOR06 | 2.000 | 1 | 217.897 | 22.500 |
| SENSOR06 | 4.000 | 1 | 217.897 | 22.500 |
| SENSOR06 | 6.000 | 171 | 147.029 | 22.500 |
| SENSOR06 | 8.000 | 29 | 90.578 | 22.500 |
| SENSOR06 | 10.000 | 37 | 38.163 | 22.500 |
| SENSOR07 | 2.000 | 1 | 217.894 | 22.800 |
| SENSOR07 | 4.000 | 1 | 217.894 | 22.800 |
| SENSOR07 | 6.000 | 6 | 217.699 | 22.800 |
| SENSOR07 | 8.000 | 16 | 101.185 | 22.800 |
| SENSOR07 | 10.000 | 41 | 55.390 | 22.800 |
| SENSOR08 | 2.000 | 1 | 217.864 | 22.300 |
| SENSOR08 | 4.000 | 1 | 217.864 | 22.300 |
| SENSOR08 | 6.000 | 1 | 217.864 | 22.300 |
| SENSOR08 | 8.000 | 1 | 217.864 | 22.300 |
| SENSOR08 | 10.000 | 65 | 142.186 | 22.300 |
| SENSOR09 | 2.000 | 1 | 45.439 | 12.700 |
| SENSOR09 | 4.000 | 1 | 45.439 | 12.700 |
| SENSOR09 | 6.000 | 72 | 39.969 | 12.700 |
| SENSOR09 | 8.000 | 15 | 10.803 | 12.700 |
| SENSOR09 | 10.000 | 7 | 4.601 | 12.700 |

### Target-sensor candidates (descriptive only — no target selected)

| sensor | coverage_fraction | longest_segment_h | n_gaps | total_gap_h | temp_valid | temp_std | temp_median | span_h |
|---|---|---|---|---|---|---|---|---|
| SENSOR02 | 1.000 | 218.026 | 0 | 0.000 | 156980 | 6.422 | 9.300 | 218.026 |
| SENSOR08 | 1.000 | 217.864 | 0 | 0.000 | 156863 | 2.086 | 10.800 | 217.864 |
| SENSOR04 | 1.000 | 210.065 | 0 | 0.000 | 151248 | 2.185 | 7.400 | 210.065 |
| SENSOR05 | 1.000 | 43.257 | 0 | 0.000 | 31146 | 1.263 | 7.700 | 43.257 |
| SENSOR06 | 1.000 | 217.897 | 0 | 0.000 | 156887 | 2.169 | 6.700 | 217.897 |
| SENSOR09 | 1.000 | 45.439 | 0 | 0.000 | 32717 | 1.614 | 6.600 | 45.439 |
| SENSOR07 | 1.000 | 217.894 | 0 | 0.000 | 156885 | 2.118 | 7.500 | 217.894 |
| SENSOR01 | 0.994 | 165.628 | 1 | 1.343 | 156019 | 5.777 | 9.400 | 218.033 |
| SENSOR03 | 0.538 | 117.282 | 2 | 100.664 | 84450 | 1.443 | 6.000 | 217.951 |

![Temperature timelines (raw)](../reports/figures/audit_raw_timelines.png)

![Data availability (raw)](../reports/figures/audit_raw_availability.png)

![Sampling intervals (raw)](../reports/figures/audit_raw_intervals.png)

## Source: `preprocessed` (9 logger files)

### Parsing statistics

| sensor | total_lines | header_lines | blank_lines | rows_without_timestamp | malformed_lines | rows_loaded | timestamp_unparseable | temperature_unparseable | humidity_unparseable |
|---|---|---|---|---|---|---|---|---|---|
| SENSOR01_preprocessed | 156836 | 1 | 0 | 0 | 0 | 156835 | 0 | 0 | 0 |
| SENSOR02_preprocessed | 156836 | 1 | 0 | 0 | 0 | 156835 | 0 | 0 | 0 |
| SENSOR03_preprocessed | 156836 | 1 | 0 | 0 | 0 | 156835 | 0 | 0 | 0 |
| SENSOR04_preprocessed | 156836 | 1 | 0 | 0 | 0 | 156835 | 0 | 0 | 0 |
| SENSOR05_preprocessed | 156836 | 1 | 0 | 0 | 0 | 156835 | 0 | 0 | 0 |
| SENSOR06_preprocessed | 156836 | 1 | 0 | 0 | 0 | 156835 | 0 | 0 | 0 |
| SENSOR07_preprocessed | 156836 | 1 | 0 | 0 | 0 | 156835 | 0 | 0 | 0 |
| SENSOR08_preprocessed | 156836 | 1 | 0 | 0 | 0 | 156835 | 0 | 0 | 0 |
| SENSOR09_preprocessed | 156836 | 1 | 0 | 0 | 0 | 156835 | 0 | 0 | 0 |

### Coverage and sampling

| sensor | first_timestamp | last_timestamp | span_h | rows | coverage_fraction | timestamp_duplicates | timestamp_out_of_order | interval_median_s | interval_p95_s | interval_max_s | n_gaps | total_gap_h | longest_gap_s | longest_segment_h |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| SENSOR01_preprocessed | 2024-09-02 09:35:25 | 2024-09-11 11:24:55 | 217.825 | 156835 | 0.994 | 0 | 0 | 5.000 | 5.000 | 5.000 | 0 | 0.000 | 0.000 | 165.479 |
| SENSOR02_preprocessed | 2024-09-02 09:35:25 | 2024-09-11 11:24:55 | 217.825 | 156835 | 1.000 | 0 | 0 | 5.000 | 5.000 | 5.000 | 0 | 0.000 | 0.000 | 217.825 |
| SENSOR03_preprocessed | 2024-09-02 09:35:25 | 2024-09-11 11:24:55 | 217.825 | 156835 | 0.538 | 0 | 0 | 5.000 | 5.000 | 5.000 | 0 | 0.000 | 0.000 | 117.282 |
| SENSOR04_preprocessed | 2024-09-02 09:35:25 | 2024-09-11 11:24:55 | 217.825 | 156835 | 0.964 | 0 | 0 | 5.000 | 5.000 | 5.000 | 0 | 0.000 | 0.000 | 209.954 |
| SENSOR05_preprocessed | 2024-09-02 09:35:25 | 2024-09-11 11:24:55 | 217.825 | 156835 | 0.198 | 0 | 0 | 5.000 | 5.000 | 5.000 | 0 | 0.000 | 0.000 | 43.194 |
| SENSOR06_preprocessed | 2024-09-02 09:35:25 | 2024-09-11 11:24:55 | 217.825 | 156835 | 1.000 | 0 | 0 | 5.000 | 5.000 | 5.000 | 0 | 0.000 | 0.000 | 217.825 |
| SENSOR07_preprocessed | 2024-09-02 09:35:25 | 2024-09-11 11:24:55 | 217.825 | 156835 | 1.000 | 0 | 0 | 5.000 | 5.000 | 5.000 | 0 | 0.000 | 0.000 | 217.825 |
| SENSOR08_preprocessed | 2024-09-02 09:35:25 | 2024-09-11 11:24:55 | 217.825 | 156835 | 1.000 | 0 | 0 | 5.000 | 5.000 | 5.000 | 0 | 0.000 | 0.000 | 217.825 |
| SENSOR09_preprocessed | 2024-09-02 09:35:25 | 2024-09-11 11:24:55 | 217.825 | 156835 | 0.208 | 0 | 0 | 5.000 | 5.000 | 5.000 | 0 | 0.000 | 0.000 | 45.415 |

### Temperature (°C, readings inside physical range)

| sensor | temp_valid | temp_nan | temp_out_of_range | temp_min | temp_p01 | temp_median | temp_mean | temp_p99 | temp_max | temp_std |
|---|---|---|---|---|---|---|---|---|---|---|
| SENSOR01_preprocessed | 155869 | 966 | 0 | 5.300 | 5.700 | 9.400 | 11.339 | 22.700 | 42.200 | 5.774 |
| SENSOR02_preprocessed | 156835 | 0 | 0 | 5.800 | 6.200 | 9.300 | 11.935 | 32.700 | 38.700 | 6.419 |
| SENSOR03_preprocessed | 84444 | 72391 | 0 | 4.800 | 5.200 | 6.000 | 6.543 | 11.500 | 12.300 | 1.438 |
| SENSOR04_preprocessed | 151168 | 5667 | 0 | 5.600 | 5.900 | 7.400 | 8.359 | 13.500 | 21.900 | 2.163 |
| SENSOR05_preprocessed | 31101 | 125734 | 0 | 6.900 | 7.000 | 7.700 | 8.243 | 12.700 | 13.300 | 1.264 |
| SENSOR06_preprocessed | 156835 | 0 | 0 | 5.100 | 5.500 | 6.700 | 7.794 | 13.100 | 22.100 | 2.157 |
| SENSOR07_preprocessed | 156835 | 0 | 0 | 6.000 | 6.300 | 7.500 | 8.534 | 13.700 | 22.800 | 2.112 |
| SENSOR08_preprocessed | 156835 | 0 | 0 | 9.000 | 9.300 | 10.800 | 11.685 | 16.900 | 22.300 | 2.086 |
| SENSOR09_preprocessed | 32700 | 124135 | 0 | 5.400 | 5.700 | 6.600 | 7.319 | 12.300 | 12.700 | 1.613 |

### Humidity (%RH, readings inside physical range)

| sensor | hum_valid | hum_nan | hum_out_of_range | hum_min | hum_median | hum_mean | hum_max | hum_std |
|---|---|---|---|---|---|---|---|---|
| SENSOR01_preprocessed | 155869 | 966 | 0 | 26.100 | 77.000 | 75.240 | 99.900 | 11.082 |
| SENSOR02_preprocessed | 156835 | 0 | 0 | 28.000 | 76.000 | 74.368 | 99.900 | 12.224 |
| SENSOR03_preprocessed | 84444 | 72391 | 0 | 67.000 | 87.800 | 87.263 | 99.900 | 5.213 |
| SENSOR04_preprocessed | 151168 | 5667 | 0 | 53.900 | 78.900 | 79.077 | 99.900 | 7.585 |
| SENSOR05_preprocessed | 31101 | 125734 | 0 | 52.400 | 70.300 | 70.296 | 91.900 | 5.145 |
| SENSOR06_preprocessed | 156835 | 0 | 0 | 53.700 | 79.200 | 79.606 | 99.900 | 8.330 |
| SENSOR07_preprocessed | 156835 | 0 | 0 | 53.500 | 83.500 | 83.058 | 99.900 | 8.123 |
| SENSOR08_preprocessed | 156835 | 0 | 0 | 41.200 | 63.400 | 63.816 | 89.400 | 6.481 |
| SENSOR09_preprocessed | 32700 | 124135 | 0 | 55.600 | 78.400 | 78.218 | 99.900 | 6.920 |

### Ten longest gaps across all loggers

_(no gaps above the threshold)_

### Exploratory threshold crossings (EXPERIMENTAL thresholds)

| sensor | threshold_c | events | total_h | max_peak_c |
|---|---|---|---|---|
| SENSOR01_preprocessed | 2.000 | 2 | 216.482 | 42.200 |
| SENSOR01_preprocessed | 4.000 | 2 | 216.482 | 42.200 |
| SENSOR01_preprocessed | 6.000 | 60 | 207.358 | 42.200 |
| SENSOR01_preprocessed | 8.000 | 10 | 129.872 | 42.200 |
| SENSOR01_preprocessed | 10.000 | 47 | 96.383 | 42.200 |
| SENSOR02_preprocessed | 2.000 | 1 | 217.825 | 38.700 |
| SENSOR02_preprocessed | 4.000 | 1 | 217.825 | 38.700 |
| SENSOR02_preprocessed | 6.000 | 5 | 217.114 | 38.700 |
| SENSOR02_preprocessed | 8.000 | 20 | 132.996 | 38.700 |
| SENSOR02_preprocessed | 10.000 | 25 | 95.064 | 38.700 |
| SENSOR03_preprocessed | 2.000 | 1 | 117.282 | 12.300 |
| SENSOR03_preprocessed | 4.000 | 1 | 117.282 | 12.300 |
| SENSOR03_preprocessed | 6.000 | 228 | 53.542 | 12.300 |
| SENSOR03_preprocessed | 8.000 | 19 | 16.293 | 12.300 |
| SENSOR03_preprocessed | 10.000 | 14 | 5.656 | 12.300 |
| SENSOR04_preprocessed | 2.000 | 1 | 209.954 | 21.900 |
| SENSOR04_preprocessed | 4.000 | 1 | 209.954 | 21.900 |
| SENSOR04_preprocessed | 6.000 | 20 | 205.037 | 21.900 |
| SENSOR04_preprocessed | 8.000 | 9 | 97.643 | 21.900 |
| SENSOR04_preprocessed | 10.000 | 32 | 50.471 | 21.900 |
| SENSOR05_preprocessed | 2.000 | 1 | 43.194 | 13.300 |
| SENSOR05_preprocessed | 4.000 | 1 | 43.194 | 13.300 |
| SENSOR05_preprocessed | 6.000 | 1 | 43.194 | 13.300 |
| SENSOR05_preprocessed | 8.000 | 13 | 14.999 | 13.300 |
| SENSOR05_preprocessed | 10.000 | 6 | 4.397 | 13.300 |
| SENSOR06_preprocessed | 2.000 | 1 | 217.825 | 22.100 |
| SENSOR06_preprocessed | 4.000 | 1 | 217.825 | 22.100 |
| SENSOR06_preprocessed | 6.000 | 170 | 146.942 | 22.100 |
| SENSOR06_preprocessed | 8.000 | 29 | 90.519 | 22.100 |
| SENSOR06_preprocessed | 10.000 | 37 | 38.104 | 22.100 |
| SENSOR07_preprocessed | 2.000 | 1 | 217.825 | 22.800 |
| SENSOR07_preprocessed | 4.000 | 1 | 217.825 | 22.800 |
| SENSOR07_preprocessed | 6.000 | 6 | 217.629 | 22.800 |
| SENSOR07_preprocessed | 8.000 | 16 | 101.153 | 22.800 |
| SENSOR07_preprocessed | 10.000 | 41 | 55.358 | 22.800 |
| SENSOR08_preprocessed | 2.000 | 1 | 217.825 | 22.300 |
| SENSOR08_preprocessed | 4.000 | 1 | 217.825 | 22.300 |
| SENSOR08_preprocessed | 6.000 | 1 | 217.825 | 22.300 |
| SENSOR08_preprocessed | 8.000 | 1 | 217.825 | 22.300 |
| SENSOR08_preprocessed | 10.000 | 64 | 142.137 | 22.300 |
| SENSOR09_preprocessed | 2.000 | 1 | 45.415 | 12.700 |
| SENSOR09_preprocessed | 4.000 | 1 | 45.415 | 12.700 |
| SENSOR09_preprocessed | 6.000 | 72 | 39.946 | 12.700 |
| SENSOR09_preprocessed | 8.000 | 14 | 10.774 | 12.700 |
| SENSOR09_preprocessed | 10.000 | 7 | 4.601 | 12.700 |

### Target-sensor candidates (descriptive only — no target selected)

| sensor | coverage_fraction | longest_segment_h | n_gaps | total_gap_h | temp_valid | temp_std | temp_median | span_h |
|---|---|---|---|---|---|---|---|---|
| SENSOR02_preprocessed | 1.000 | 217.825 | 0 | 0.000 | 156835 | 6.419 | 9.300 | 217.825 |
| SENSOR07_preprocessed | 1.000 | 217.825 | 0 | 0.000 | 156835 | 2.112 | 7.500 | 217.825 |
| SENSOR08_preprocessed | 1.000 | 217.825 | 0 | 0.000 | 156835 | 2.086 | 10.800 | 217.825 |
| SENSOR06_preprocessed | 1.000 | 217.825 | 0 | 0.000 | 156835 | 2.157 | 6.700 | 217.825 |
| SENSOR01_preprocessed | 0.994 | 165.479 | 0 | 0.000 | 155869 | 5.774 | 9.400 | 217.825 |
| SENSOR04_preprocessed | 0.964 | 209.954 | 0 | 0.000 | 151168 | 2.163 | 7.400 | 217.825 |
| SENSOR03_preprocessed | 0.538 | 117.282 | 0 | 0.000 | 84444 | 1.438 | 6.000 | 217.825 |
| SENSOR09_preprocessed | 0.208 | 45.415 | 0 | 0.000 | 32700 | 1.613 | 6.600 | 217.825 |
| SENSOR05_preprocessed | 0.198 | 43.194 | 0 | 0.000 | 31101 | 1.264 | 7.700 | 217.825 |

![Temperature timelines (preprocessed)](../reports/figures/audit_preprocessed_timelines.png)

![Data availability (preprocessed)](../reports/figures/audit_preprocessed_availability.png)

![Sampling intervals (preprocessed)](../reports/figures/audit_preprocessed_intervals.png)

## Experiment actions and overview files

### experiment_actions.csv

- Rows: 127
- Columns: Date, Action, Start Time, End Time
- Timestamp detection: Date + Start Time columns (action-log layout)
- Timestamp range: 2024-09-02 09:45:00 → 2024-09-11 11:22:00 (0 unparseable rows)
- Values in `Date`: 2024-09-09 (×26), 2024-09-05 (×22), 2024-09-02 (×21), 2024-09-06 (×17), 2024-09-04 (×16), 2024-09-03 (×12), 2024-09-10 (×7), 2024-09-11 (×6)
- Values in `Action`: Door opened (×56), Door closed (×51), Products in (×9), Products out (×9), Begin (×1), End (×1)
- Action-log span: 2024-09-02 09:45:00 → 2024-09-11 11:22:00 over 8 distinct days; rows with End < Start: 0

Per-action row counts and the interval between the logged Start Time and End Time (how these intervals map to physical door state must be confirmed from the paper):

| action | rows | Start→End min (min) | median | max |
|---|---|---|---|---|
| Begin | 1 | 0.000 | 0.000 | 0.000 |
| Door opened | 56 | 1.000 | 15.000 | 30.000 |
| Door closed | 51 | 0.000 | 30.000 | 160.000 |
| Products in | 9 | 0.000 | 0.000 | 0.000 |
| Products out | 9 | 0.000 | 0.000 | 0.000 |
| End | 1 | 0.000 | 0.000 | 0.000 |


First rows exactly as stored:

| Date | Action | Start Time | End Time |
|---|---|---|---|
| 2024-09-02 | Begin | 09:45:00 | 09:45:00 |
| 2024-09-02 | Door opened | 10:45:00 | 10:46:00 |
| 2024-09-02 | Door closed | 10:46:00 | 10:51:00 |
| 2024-09-02 | Door opened | 10:51:00 | 10:52:00 |
| 2024-09-02 | Door closed | 10:52:00 | 10:57:00 |

### overview.csv

- Rows: 42
- Columns: Sensor, SENSOR01, SENSOR02, SENSOR03, SENSOR04, SENSOR05, SENSOR06, SENSOR07, SENSOR08, SENSOR09
- Timestamp detection: no timestamp column could be parsed from column names

First rows exactly as stored:

| Sensor | SENSOR01 | SENSOR02 | SENSOR03 | SENSOR04 | SENSOR05 | SENSOR06 | SENSOR07 | SENSOR08 | SENSOR09 |
|---|---|---|---|---|---|---|---|---|---|
| Start | 2024-09-02 09:26:30 | 2024-09-02 09:26:20 | 2024-09-02 09:27:50 | 2024-09-02 09:28:45 | 2024-09-09 16:13:15 | 2024-09-02 09:31:55 | 2024-09-02 09:33:30 | 2024-09-02 09:35:25 | 2024-09-09 14:00:00 |
| End | 2024-09-11 11:28:30 | 2024-09-11 11:27:55 | 2024-09-11 11:24:55 | 2024-09-11 03:32:40 | 2024-09-11 11:28:40 | 2024-09-11 11:25:45 | 2024-09-11 11:27:10 | 2024-09-11 11:27:15 | 2024-09-11 11:26:20 |
| Missing Start | 2024-09-09 07:04:15 |  | 2024-09-02 09:35:25 | 2024-09-11 03:32:45 | 2024-09-02 09:35:25 |  |  |  | 2024-09-02 09:35:25 |
| Missing End | 2024-09-09 08:24:40 |  | 2024-09-06 14:07:55 | 2024-09-11 11:24:55 | 2024-09-09 16:13:10 |  |  |  | 2024-09-09 13:59:55 |
| Length | 155869 | 156835 | 84444 | 151168 | 31101 | 156835 | 156835 | 156835 | 32700 |

## TEAM TO COMPLETE after reviewing the above

- [ ] Which logger file corresponds to which physical placement (fixed vs. movable / water-crate)? This mapping is NOT in the logger CSVs; confirm from `overview.csv`, `experiment_actions.csv` or the ACSOS-C paper before using it. Do not guess.
- [ ] Do the logged actions distinguish door openings from sensor moves? Record the exact labels.
- [ ] Candidate prediction target and justification (completeness, continuity, signal variation).
- [ ] Whether any experimental threshold produces genuine events; decide and justify the threshold or state that excursion labelling is not supported.
- [ ] Read DOI 10.3390/jsan14050102 (journal article derived from this dataset) and note overlap with ColdPulse.

## Limitations of this audit

- Timestamps are naive local logger times; no timezone or clock-drift check was possible.
- Physical-range checks only catch impossible readings, not sensor bias or drift.
- Crossing counts depend on the experimental thresholds and duration filter in `configs/audit.json`.
- Door-opening events are disturbances, not temperature excursions; they are not conflated here.
