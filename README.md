# RoadSafe Analytics

RoadSafe Analytics is a Flask based academic demonstration for exploring road accident and fatality records. It provides seven pages: Home, Dashboard, Accident Analysis, Hotspot Detection, Interactive Map, Data Management, and About Project.

## Data note

No original Karnataka accident dataset was available when this project was created. The app creates `data/demo_accidents.csv` on first launch. Its synthetic values are clearly labelled in the interface and must not be reported as official accident statistics. Upload your verified CSV on **Data Management** to replace demo data for the current server session.

The required CSV headers are `District`, `Year`, `Accident Count`, and `Death Count`. Header matching is case insensitive and accepts common aliases such as `accidents` and `deaths`. Optional fields such as `Latitude`, `Longitude`, `Date`, `Severity`, `Weather`, `Road Type`, and `Vehicle Type` are retained. Invalid or missing required fields produce an error. Uploaded data is held in memory for the running session and is not saved over the demo file.

District risk score: accident-count percentile rank and death-count percentile rank are averaged with equal weight, producing a 0–100 relative score. High is 67 or above, Medium is 34–66.9, and Low is below 34. This is a descriptive comparison, not a causal or exposure-adjusted safety measure.

K-Means groups districts by scaled accident and death totals. DBSCAN is used only when uploaded rows have actual coordinates; it uses haversine distance with a 25 km neighborhood and `min_samples=2`. When coordinates are available, Gaussian Kernel Density Estimation also runs with a 10 km bandwidth. The displayed log density is relative and is not an accident probability. District aggregates never become invented map pins. The map shows a Karnataka regional extent with OpenStreetMap tiles and a district risk table; verified district boundary files are not bundled.

## Requirements

- Python 3.10 or newer
- Internet access in the browser for the hosted Chart.js, Leaflet, font, and OpenStreetMap tile assets

## Install and run on Windows

Open a new PowerShell window in this project folder and run:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python app.py
```

If PowerShell blocks activation, run the app using the virtual environment executable directly:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

Open **http://127.0.0.1:5000** in your browser. Keep the terminal open while using the site. Press `Ctrl+C` in that terminal to stop the server.

## Install and run on macOS or Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python app.py
```

Then open **http://127.0.0.1:5000**. Press `Ctrl+C` to stop the server.

## Pages and features

- **Home:** project overview, demo warning, objectives, and navigation.
- **Dashboard:** filterable totals, year trends, district comparison, and risk ranking.
- **Accident Analysis:** district/year/count filters, comparisons, year changes, district search, and filtered CSV export.
- **Hotspot Detection:** district risk rankings, K-Means grouping, silhouette score where defined, and explicit spatial-data limitations.
- **Interactive Map:** Karnataka regional map canvas with district risk indicators and district search. It does not show fabricated accident points.
- **Data Management:** CSV validation, missing/duplicate counts, row preview, and export.
- **About Project:** project background, problem, objectives, methodology, tools, and a placeholder note for literature because no presentation/references were supplied.

## API endpoints

- `GET /api/summary` — totals and chart/ranking data; accepts `district`, `year`, `min_accidents`, and `min_deaths` filters.
- `GET /api/hotspots` — risk ranking and aggregate/spatial clustering results when coordinates are available.
- `POST /api/upload` — accepts multipart CSV field `file`.
- `GET /api/export` — downloads current or filtered records as CSV.
- `GET /health` — local server health check.

For an academic submission, replace the demo dataset with verified source data and add the specific literature survey and references from your project presentation.
