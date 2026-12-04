# McIntosh County Schools: 2025-26 Georgia Milestones Results

An all-subject dashboard of McIntosh County's 2025-26 Georgia Milestones results (ELA, math, science and social studies) compared with Georgia, with observations and next steps.

**View the dashboard:** https://arosenbaum993.github.io/mcss-25-26-milestones/

## What's in it
- Proficient-or-above rates by subject, with the Georgia rate weighted to McIntosh's mix of grades and courses
- Observations and next steps
- Tests above Georgia, the largest gaps, and growth (median SGP) above and below the state median
- Gap to Georgia on every test, results by grade and course, achievement levels, and reading on grade level vs. ELA proficiency
- A full results table with McIntosh's rank among Georgia school systems

## Files
| File | What it is |
|---|---|
| `index.html` | The dashboard (self-contained; the data is embedded) |
| `data/results.json` | One row per McIntosh test with Georgia's figures and state rank (district totals only, no student data) |
| `scripts/build_results.py` | Builds `results.json` from GaDOE's system- and state-level EOG and EOC workbooks |
| `vendor/d3.min.js` | D3 v7.8.5 charting library (ISC license) |

## Source
GaDOE Georgia Milestones 2025-26: Spring 2026 EOG (grades 3-8) and full-year 2025-26 EOC, system and state level, released December 4, 2026.

2025-26 was the first year of Georgia's revised ELA standards and new ELA reporting scale, so ELA results are a baseline and are not comparable to earlier years.
