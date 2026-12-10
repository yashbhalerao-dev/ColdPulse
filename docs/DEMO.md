# Demo scenario (replay page)

Set threshold 8 degC (experimental) and horizon 15 min, then move the slider to these minutes. Values are `pgrl_newton` on SENSOR07 test-split data. These are all 5 sustained 8 degC crossings in the test split, including the miss.

| Slider minute | Replay time | Observed | Forecast +15 | What happened |
|---|---|---|---|---|
| 11426 | 10 Sep 08:00 | 6.42 | 8.91 | early warning; crossing at 08:09 |
| 11546 | 10 Sep 10:00 | 7.61 | 9.72 | warning 2 min before 10:02 |
| 11846 | 10 Sep 15:00 | 8.00 | 8.06 | marginal warning; crossing at 15:15 |
| 12904 | 11 Sep 08:38 | 6.60 | 8.57 | early warning; crossing at 08:53 |
| 10704 | 9 Sep 19:58 | - | - | MISSED: no alarm before the 19:59 crossing |

Failure case to show too: minute 13047 (11 Sep 11:01), forecast 8.75 but actual 15 minutes later 6.41.

Five events are far too few for any detection rate or lead-time claim.
