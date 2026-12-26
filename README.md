# Smart City Analytics

Urban indicators are easier to compare when changes are grouped by district and time rather than listed as unrelated readings. This synthetic dashboard illustrates trends across three sample measures.

[![Tests](https://github.com/Ykpern/smart-city-analytics/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/smart-city-analytics/actions/workflows/tests.yml)

## Compare districts only with enough observations

District A has two observed periods, whereas B has one. The independent trend report compares only A, including a traffic delta of 20 and energy delta of 30, while retaining B as non-comparable.

| Measurement | Result | Report field |
| --- | --- | --- |
| Core illustrative alerts | `1` | `alert_count` |
| Districts with more than one observation | `1` | `engineering_analysis.comparable_districts` |
| District-level period changes | 2 items (see full report) | `engineering_analysis.districts` |

`observations` contains district, period and traffic, energy and air values on supplied sample scales.

Fixture: [`examples/scenario.json`](examples/scenario.json). Fields — `observations`: array (3 items; object).

## Missing baselines are not zero growth

The core summary collects traffic, energy and air metrics by period and flags illustrative changes. The independent trend module groups observations by district, orders periods and compares first/last metric values, producing absolute and percentage change when the initial value is nonzero.

Order observations per district before comparing first and latest values. Reporting percent change only when a nonzero baseline exists avoids presenting unknown or undefined changes as measured trends.

### District trend calculation

The independent trend report orders observations by district and computes first-to-last changes for each metric, guarding division by a zero baseline.

```mermaid
flowchart TD
    A["District and period observations"] --> B["Group records by district"]
    B --> C["Sort each district by period"]
    C --> D["Select first and last observations"]
    D --> E["For traffic, energy and air compute absolute change"]
    E --> F{"Initial metric value nonzero?"}
    F -->|Yes| G["Calculate percent change"]
    F -->|No| H["Return null percent change"]
    G --> I["Record district metric trend"]
    H --> I
    I --> J{"More districts?"}
    J -->|Yes| C
    J -->|No| K["Count districts with comparable observations"]
    K --> L["District trends report"]
```

## Interpretation limits

No live municipal data or causal interpretation is provided. The synthetic measures should not be interpreted as public-health or environmental assessments.

## Repeat the experiment

**Runtime:** Python 3.12; no external Python packages required.

```sh
git clone https://github.com/Ykpern/smart-city-analytics.git
cd smart-city-analytics
python report_cli.py --input examples/scenario.json --output report.json
```

The report prints UTF-8 JSON; `--output` also saves it.

## Implementation entry points

| Module | Responsibility | Code entry points |
| --- | --- | --- |
| [`city_metrics.py`](city_metrics.py) | Aggregate city indicators | `summarize` |
| [`district_report.py`](district_report.py) | District change report (scenario orchestration) | `base_run`, `run` |
| [`district_trends.py`](district_trends.py) | Compare district-level trends | `analyze` |

## Follow-up experiment

Add a second observation for a district that previously had only one period and inspect the change report.

<details>
<summary>Run multiple inputs — optional local interfaces</summary>

[`server.py`](server.py) and [`dashboard/`](dashboard/) provide the local editor:

```sh
python server.py --port 8000
```

Open <http://127.0.0.1:8000>; edit, run and export JSON.

In another terminal, run the [client](client.py) or [batch runner](batch_runner.py):

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
python batch_runner.py examples/batch.json --workers 2
```

- Read: `GET /api/info`, `GET /api/scenario`
- Execute: `POST /api/run`, `POST /api/batch` (body: `{"items": [...], "workers": 2}`). POST request bodies are limited to 256 KiB, with a five-second socket read timeout.
- Batch: ID + scenario per entry; 16 items, 4 workers maximum. Ordered results, isolated failures, successful-input SHA-256 fingerprints.

Raw HTTP request in PowerShell:

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

These interfaces bind to loopback for local experimentation.

</details>

## Reproduce the checks

[`test_district_trends.py`](test_district_trends.py) checks the sample invariants, including:

```python
self.assertEqual(report['comparable_districts'], 1)
self.assertEqual(report['districts'][0]['changes']['energy']['delta'], 30)
```

Commands in [GitHub Actions](.github/workflows/tests.yml):

```sh
python test_city_metrics.py
python test_district_report.py
python test_server.py
python test_district_trends.py
python test_client.py
python test_batch_runner.py
```
