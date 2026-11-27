# Career-Chart Workbench: web app (v1)

A web page around the workbench. Pages: Home, One chart, Many charts (CSV upload and download), Rules, Name index.
Every result is the program's own printed output, shown as printed. The chart database is not included.

## Put it online with Render (no coding)

**Step 1. GitHub**
1. Make a free account at github.com and sign in.
2. Click **New repository**. Name it `career-chart-workbench`. Choose **Private**. Click **Create repository**.
3. On the new repository page click **uploading an existing file**.
4. Unzip this package on your computer. Drag in the files **and the `templates` folder** (keep `templates/page.html` inside `templates`). Click **Commit changes**.

**Step 2. Render**
1. Make a free account at render.com. Choose **Sign up with GitHub**.
2. Click **New +**, then **Web Service**, and pick your `career-chart-workbench` repository.
3. Render reads `render.yaml` and fills the settings. If it asks, use: Build command `pip install -r requirements.txt`; Start command `gunicorn app:app --timeout 120`; Instance type **Free**.
4. Under **Environment**, add `APP_PASSWORD` and type a password of your choice. Anyone opening the link will need it (any user name works). Leave it empty for an open app.
5. Click **Create Web Service**. After about 3 to 5 minutes the page shows a link like `https://career-chart-workbench.onrender.com`. Open it.

**To update later:** replace a file in GitHub (open it, click the pencil icon, paste, commit). Render redeploys by itself.

## Good to know
- The free plan sleeps after about 15 minutes idle; the first visit then takes about a minute. A paid plan keeps it awake.
- Birth place is entered as latitude, longitude and UTC offset, as in the workbench. A city search and historical time-zone check are planned for a later version.
- Many charts: up to 300 per upload.
- The Swiss Ephemeris library (`pyswisseph`) is free under an open-source licence (AGPL). For a public or paid app, either publish the app's code or buy a commercial licence from Astrodienst (astro.com/swisseph).
- `GET /healthz` answers "ok" without a password, for Render's health check.
