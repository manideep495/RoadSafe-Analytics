# RoadSafe Analytics

RoadSafe Analytics is now a static, browser based website ready for GitHub Pages. It uses HTML, CSS, and JavaScript; data loading, filters, CSV analysis, risk ranking, and hotspot calculations run in the visitor's browser. The existing `app.py` is retained for reference, but the GitHub Pages site does not use Flask or its API.

## Important data notice

`data/demo_accidents.csv` contains synthetic illustrative values for 20 districts and years 2019–2023. These are not official Karnataka accident statistics. The site displays this warning and uses the file only to demonstrate the interface. Upload verified data before drawing real conclusions.

Uploaded CSV data is analyzed in the current browser tab and is not sent to a server or saved. Required columns are `District`, `Year`, `Accident Count`, and `Death Count`. Common aliases such as `accidents` and `deaths` are supported. Optional columns include `Latitude`, `Longitude`, `Severity`, `Date`, `Time`, `Weather`, `Road Type`, and `Vehicle Type`.

## Features

- Seven navigable pages: Home, Dashboard, Accident Analysis, Hotspot Detection, Interactive Map, Data Management, and About Project.
- Interactive Chart.js trends, district comparisons, optional severity distribution, dashboard filters, analysis filters, district search, year change calculations, and CSV export.
- In-browser CSV validation, cleaning, duplicate removal, missing-cell summary, preview, and upload.
- Risk score: mean of the district accident-total percentile and death-total percentile. High is 67 or above, Medium is 34–66.9, and Low is below 34. This relative score is descriptive, not exposure adjusted or causal.
- If severity values exist, a separate percentile ranking weights Fatal/Critical/Severe as 3, Serious/Moderate/Major as 2, Minor/Slight/Low as 1, and unrecognized labels as 0.
- K-Means groups districts on standardized accident and death totals. Silhouette score is shown when defined.
- Coordinate based DBSCAN (haversine, 25 km radius, minimum 2 points) and Gaussian KDE (10 km bandwidth) run only when uploaded coordinate rows exist. KDE log density is relative, not an accident probability. Larger uploads are limited to 1,500 coordinate rows for browser responsiveness, and that sampling is disclosed in the interface.
- No geographic coordinates, district polygons, or crash pins are invented. The map is a Karnataka regional OpenStreetMap view with district-level risk indicators alongside it; district boundary data is not bundled.
- The dashboard **Download report** button opens the browser print dialog. Choose **Save as PDF** to export a PDF.

## Run locally

You can open `index.html` directly in a browser, but browsers may block fetching the demo CSV from a `file://` URL. A tiny local web server is more reliable.

With Python installed, open PowerShell or a terminal in this project directory and run:

```powershell
python -m http.server 8000
```

Then visit **http://localhost:8000**. Stop the server with `Ctrl+C`.

No Python packages or `requirements.txt` are needed for the static website.

## Deploy to GitHub Pages

1. Create an empty GitHub repository. From this project folder, push the files:

   ```bash
   git init
   git add .
   git commit -m "Publish RoadSafe Analytics"
   git branch -M main
   git remote add origin https://github.com/YOUR-USERNAME/YOUR-REPOSITORY.git
   git push -u origin main
   ```

   Replace the two placeholders with your GitHub username and repository name. `.gitignore` excludes the local `.venv` folder.
2. On GitHub, open **Settings → Pages**.
3. Under **Build and deployment**, choose **Deploy from a branch**.
4. Choose the `main` branch and `/(root)` folder, then click **Save**.
5. Wait for the Pages deployment to finish. Open the URL shown in **Settings → Pages**. For a project repository it will look like `https://YOUR-USERNAME.github.io/YOUR-REPOSITORY/`.

The site uses relative local paths (`static/css/style.css`, `static/js/app.js`, and `data/demo_accidents.csv`) and hash based navigation, so it works under a repository subpath. Chart.js, Leaflet, fonts, and OpenStreetMap tiles load from external services, so those visual features need internet access. The included `.nojekyll` file avoids Jekyll processing.

## Project files

- `index.html` — GitHub Pages entry point.
- `static/css/style.css` — responsive dashboard styling.
- `static/js/app.js` — navigation, data processing, charts, CSV upload/export, and analysis.
- `data/demo_accidents.csv` — synthetic demo data, clearly labelled in the UI.
- `app.py`, `templates/`, and `requirements.txt` — retained from the earlier Flask version; not required for GitHub Pages.
