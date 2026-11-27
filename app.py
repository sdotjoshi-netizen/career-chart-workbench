"""Career-Chart Workbench: web app (v1).
A thin web page around workbench.py. Every result is the program's own printed output, shown as printed."""
import csv, io, os, re, subprocess, sys, tempfile
from functools import wraps
import markdown
from flask import Flask, Response, render_template, request

HERE = os.path.dirname(os.path.abspath(__file__))
app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 1024 * 1024          # 1 MB upload limit
MAX_ROWS = 300                                           # charts per compile
APP_PASSWORD = os.environ.get("APP_PASSWORD", "")        # leave unset for an open app

def needs_login(f):
    @wraps(f)
    def wrap(*a, **k):
        if APP_PASSWORD:
            auth = request.authorization
            if not auth or auth.password != APP_PASSWORD:
                return Response("Password needed.", 401, {"WWW-Authenticate": 'Basic realm="Workbench"'})
        return f(*a, **k)
    return wrap

def run(args, timeout=90):
    """Run workbench.py exactly as on the command line; return its printed output."""
    p = subprocess.run([sys.executable, os.path.join(HERE, "workbench.py")] + args, cwd=HERE,
                       capture_output=True, text=True, timeout=timeout)
    return p.stdout if p.returncode == 0 else (p.stdout + "\n" + p.stderr).strip()

def md(text):
    return markdown.markdown(text, extensions=["tables"])

def page(**kw):
    return render_template("page.html", **kw)

@app.route("/")
@needs_login
def home():
    return page(active="home", title="Career-Chart Workbench")

@app.route("/chart", methods=["GET", "POST"])
@needs_login
def chart():
    f = request.form
    if request.method == "GET":
        return page(active="chart", title="One chart", form={})
    d = {k: f.get(k, "").strip() for k in ("label", "tzname", "date", "time", "offset", "lat", "lon", "edu17", "rules")}
    err = []
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", d["date"]): err.append("Date must look like 1981-12-11.")
    if not re.fullmatch(r"\d{1,2}:\d{2}(:\d{2})?", d["time"]): err.append("Time must look like 09:33 or 14:40:00 (24-hour, local time).")
    if not re.fullmatch(r"[+-]\d{1,2}(:\d{2})?", d["offset"]): err.append("UTC offset must look like +05:30 or -08:00.")
    for k in ("lat", "lon"):
        if not re.fullmatch(r"-?\d+(\.\d+)?|\d+\s*[NSEWnsew]\s*\d*\s*\d*", d[k]): err.append(f"{k.title()}itude must look like 26 N 50 or 26.83.")
    if d["rules"] and not re.fullmatch(r"all|R\d+(,\s*R\d+)*", d["rules"]): err.append("Rules must be blank, all, or like R1,R2.")
    if err: return page(active="chart", title="One chart", form=d, errors=err)
    args = ["chart", "--label", d["label"] or "Chart", "--date", d["date"], "--time", d["time"], "--offset", d["offset"],
            "--lat", d["lat"], "--lon", d["lon"]]
    if d["tzname"]: args += ["--tzname", d["tzname"]]
    if d["edu17"] in ("Y", "N"): args += ["--edu17", d["edu17"]]
    if d["rules"]: args += ["--rules", d["rules"].replace(" ", "")]
    return page(active="chart", title="One chart", form=d, result=md(run(args)))

@app.route("/compile", methods=["GET", "POST"])
@needs_login
def compile_view():
    if request.method == "GET":
        return page(active="compile", title="Many charts")
    up = request.files.get("file")
    if not up or not up.filename.lower().endswith(".csv"):
        return page(active="compile", title="Many charts", errors=["Please choose a .csv file made from the template."])
    raw = up.read().decode("utf-8-sig", errors="replace")
    rows = list(csv.reader(io.StringIO(raw)))
    if len(rows) - 1 > MAX_ROWS:
        return page(active="compile", title="Many charts", errors=[f"This app compiles up to {MAX_ROWS} charts at a time."])
    with tempfile.TemporaryDirectory() as tmp:
        src, out = os.path.join(tmp, "charts.csv"), os.path.join(tmp, "compiled.csv")
        open(src, "w", encoding="utf-8", newline="").write(raw)
        rules = (request.form.get("rules") or "all").strip()
        if not re.fullmatch(r"all|R\d+(,\s*R\d+)*", rules): rules = "all"
        printed = run(["compile", "--charts", src, "--rules", rules.replace(" ", ""), "--out", out], timeout=170)
        csv_text = open(out, encoding="utf-8-sig").read() if os.path.exists(out) else ""
    return page(active="compile", title="Many charts", result=md(printed), csv_text=csv_text)

@app.route("/rules")
@needs_login
def rules():
    return page(active="rules", title="Rules", result=f"<pre>{run(['rules'])}</pre>")

@app.route("/index")
@needs_login
def name_index():
    return page(active="index", title="Name index", result=md(run(["labels"])))

@app.route("/template.csv")
@needs_login
def template():
    return Response(open(os.path.join(HERE, "MY_CHARTS_TEMPLATE.csv"), encoding="utf-8").read(), mimetype="text/csv",
                    headers={"Content-Disposition": "attachment; filename=MY_CHARTS_TEMPLATE.csv"})

@app.route("/healthz")
def healthz(): return "ok"

@app.route("/download", methods=["POST"])
@needs_login
def download():
    return Response(request.form.get("csv", ""), mimetype="text/csv",
                    headers={"Content-Disposition": "attachment; filename=compiled.csv"})

if __name__ == "__main__":
    app.run(debug=False, port=int(os.environ.get("PORT", 5000)))
