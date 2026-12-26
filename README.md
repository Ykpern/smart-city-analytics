# Smart City Analytics

[![Tests](https://github.com/Ykpern/smart-city-analytics/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/smart-city-analytics/actions/workflows/tests.yml)

Urban indicators are easier to compare when changes are grouped by district and time rather than listed as unrelated readings. This synthetic dashboard illustrates trends across three sample measures.

## How it works

The core summary collects traffic, energy and air metrics by period and flags illustrative changes. The independent trend module groups observations by district, orders periods and compares first/last metric values, producing absolute and percentage change when the initial value is nonzero.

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

## Getting started

**Requirements:** Python 3.12 (CI version). The repository has no third-party package installation step.

```sh
git clone https://github.com/Ykpern/smart-city-analytics.git
cd smart-city-analytics
```

Run the complete example without starting a server:

```sh
python report_cli.py --input examples/scenario.json --output report.json
```

For the interactive workbench, start the local service:

```sh
python server.py --port 8000
```

Visit <http://127.0.0.1:8000>. The page loads a sample scenario, lets you edit its JSON, sends it to the local workflow and displays the returned report. Use the export feature to save a JSON result.

## Input and sample results

`observations` contains district, period and traffic, energy and air values on supplied sample scales.

| Field | Shape in the fixture |
| --- | --- |
| `observations` | array (3 items; object) |

The shipped input in `examples/scenario.json` is reproduced below.

```json
{
  "observations": [
    {
      "period": 1,
      "district": "A",
      "traffic": 70,
      "energy": 80,
      "air": 50
    },
    {
      "period": 2,
      "district": "A",
      "traffic": 90,
      "energy": 110,
      "air": 65
    },
    {
      "period": 2,
      "district": "B",
      "traffic": 20,
      "energy": 30,
      "air": 10
    }
  ]
}
```

### What to look for in the report

The values below come from an actual local run of the shipped fixture. Arrays and long objects are summarized where necessary; the full command output contains every field. Timings, random IDs or platform-dependent measurements can vary.

| Result field | Meaning | Sample result |
| --- | --- | --- |
| `alert_count` | Core illustrative alerts | `1` |
| `engineering_analysis.comparable_districts` | Districts with more than one observation | `1` |
| `engineering_analysis.districts` | District-level period changes | 2 items (see full report) |

The `engineering_analysis` section comes from `district_trends.py`. It uses the assumptions described in the implementation notes above.

### Experiment

Add a second observation for a district that previously had only one period and inspect the change report.

## Repository map

| File or directory | Responsibility |
| --- | --- |
| [`city_metrics.py`](city_metrics.py) | Aggregate city indicators. |
| [`district_report.py`](district_report.py) | Parse the current scenario and assemble the primary and independent reports. |
| [`district_trends.py`](district_trends.py) | Compare district-level trends. |
| [`examples/scenario.json`](examples/scenario.json) | Reproducible input used by the report and tests. |
| `report_cli.py` | Offline JSON entry point, validation and optional atomic report output. |
| `server.py` | Loopback HTTP API and static workbench assets. |
| `client.py` | Local HTTP client with JSON responses and structured errors. |
| `batch_runner.py` / `examples/batch.json` | Bounded concurrent execution and its runnable input. |
| `dashboard/` | HTML, CSS and JavaScript for the scenario editor and report view. |
| `test_*` | Standalone core tests plus scenario, analysis and integration verification. |
| `.github/workflows/tests.yml` | CI commands for the repository. |

## Local API and batch execution

The service listens on loopback; it is for development rather than public deployment. While the server is running, the Python client can execute the same scenario through HTTP:

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
```

| Method | Endpoint | Behavior |
| --- | --- | --- |
| `GET` | `/api/info` | Project title and request-size metadata. |
| `GET` | `/api/scenario` | Complete sample scenario. |
| `POST` | `/api/run` | Accept one JSON scenario and return its report. |
| `POST` | `/api/batch` | Accept `{ "items": [...], "workers": 2 }` and return ordered per-scenario results. |

Example of an equivalent request in PowerShell (with the server running):

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

Run several scenarios locally without HTTP:

```sh
python batch_runner.py examples/batch.json --workers 2
```

Each batch entry includes a unique ID and a scenario object. The batch runner accepts up to sixteen scenarios and four workers, preserves input order, isolates invalid entries and includes a SHA-256 fingerprint of each successful input. No report is written unless an output path is explicitly requested.

## Tests

The scenario and `district_trends.py` tests check sample-specific behavior, the merged report and preservation of the input. Server and client tests make real loopback HTTP requests; the batch tests cover bounded execution, order and failure isolation.

A regression check from [`test_district_trends.py`](test_district_trends.py) pins the following sample expectations (excerpt):

```python
self.assertEqual(report['comparable_districts'], 1)
self.assertEqual(report['districts'][0]['changes']['energy']['delta'], 30)
```

Run the same standalone test scripts configured in GitHub Actions:

```sh
python test_city_metrics.py
python test_district_report.py
python test_server.py
python test_district_trends.py
python test_client.py
python test_batch_runner.py
```

## Scope and trade-offs

No live municipal data or causal interpretation is provided. The synthetic measures should not be interpreted as public-health or environmental assessments.
