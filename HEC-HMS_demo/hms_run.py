"""
hms_run.py: run the Chukha model (HEC-HMS) from Python.

    model/ (with its input Forecast.dss, ready)  ->  HEC-HMS runs "Run 1"  ->  the peaks  ->  database (forecast_output)

- The input is ready: model/Forecast.dss holds the rain and temperature of the forecast of 28 Oct 2026, 06 UTC
  (+ the 20 days before). The live system writes this file itself before every run.
- HEC-HMS has its own Python inside (Jython). We write a 4-line script for it, and HEC-HMS runs it.
- All times here are UTC.
"""
import os
import pathlib
import shutil
import sqlite3
import subprocess
import xml.etree.ElementTree as ET

import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE / "data"
MODEL = HERE / "model"        # the model files: never changed, every run uses a copy
RUNS = HERE / "runs"          # the copies
DB = HERE.parent / "hydro_lab.db"      # the labs' database (Lab 02 fills it; else the saved copy in data/database/)
CYCLE = "2026-10-28 06:00"                      # the forecast run we use: 06 UTC of 28 Oct 2026

# name in the model -> place
PLACES = {
    "Sink-1": "Chhukha dam",
    "J10": "Damchu",
    "J19": "Lungtenphu",
    "J6": "Bongde Paro",
    "J14": "Haa",
}


def find_hms(path=r"C:\Program Files\HEC\HEC-HMS\4.13\HEC-HMS.cmd"):
    """Where HEC-HMS is. Give another path if it is installed somewhere else."""
    if not os.path.exists(path):
        raise FileNotFoundError("HEC-HMS not found at " + path + ". Give the path: find_hms(r'...\\HEC-HMS.cmd')")
    return path


def slash(path):
    return str(path).replace("\\", "/")      # HEC-HMS's Python likes / in paths


# ---------------------------------------------------------------------------------------------
# 1. The input (to look at it: the same numbers are already inside model/Forecast.dss)
# ---------------------------------------------------------------------------------------------
def open_db():
    """The labs' database. No forecast in it (Lab 02 not run on this PC)? It is filled from the saved copy, as in Labs 04 and 05."""
    db = sqlite3.connect(DB)
    tables = pd.read_sql("SELECT name FROM sqlite_master", db)["name"].tolist()
    if "forecast_input" in tables:
        print("forecast_input : in the database")
    else:
        pd.read_csv(HERE.parent / "data" / "database" / "forecast_input.csv").to_sql("forecast_input", db, index=False)
        print("forecast_input : filled from data/database/")
    return db


def read_inputs(db, warmup=True):
    """Rain and temperature for the model: the forecast from the database (+ the 20 days before, the warm-up)."""
    forecast = pd.read_sql("SELECT subbasin, time, rain_mm, temp_C FROM forecast_input WHERE cycle = ?",
                           db, params=[CYCLE], parse_dates=["time"])
    if forecast.empty:
        raise ValueError("No forecast " + CYCLE + " in the database. Run Lab 02 first.")
    forecast["part"] = "forecast"
    if not warmup:
        return forecast
    before = pd.read_csv(DATA / "input" / "warmup_20_days.csv", parse_dates=["time"])
    before["part"] = "warm-up"
    return pd.concat([before, forecast]).sort_values(["subbasin", "time"])


# ---------------------------------------------------------------------------------------------
# 2. A copy of the model
# ---------------------------------------------------------------------------------------------
def copy_model(name):
    """Copy model/ to runs/<name>/. The run works on the copy; model/ stays as it is."""
    folder = RUNS / name
    if folder.exists():
        shutil.rmtree(folder)
    shutil.copytree(MODEL, folder)
    return folder


# ---------------------------------------------------------------------------------------------
# 3. Run
# ---------------------------------------------------------------------------------------------
def compute(hms, folder):
    """Run "Run 1". HEC-HMS writes in Run_1.log whether it worked."""
    folder = pathlib.Path(folder)
    for old in ["Run_1.dss", "Run_1.log"]:
        if (folder / old).exists():
            (folder / old).unlink()
    script = folder / "_run.py"
    script.write_text(
        "from hms.model import Project\n"
        f'project = Project.open("{slash(folder / "Chukka.hms")}")\n'
        'project.computeRun("Run 1")\n'
        "project.close()\n"
    )
    subprocess.run([hms, "-s", str(script)], cwd=os.path.dirname(hms), capture_output=True, text=True)
    log = (folder / "Run_1.log").read_text(errors="replace") if (folder / "Run_1.log").exists() else ""
    if "Finished computing" not in log or "\nERROR" in log:
        raise RuntimeError("The run failed. See " + str(folder / "Run_1.log"))
    return log


# ---------------------------------------------------------------------------------------------
# 4. The result: HEC-HMS's own summary (results/RUN_Run_1.results, an XML text file)
# ---------------------------------------------------------------------------------------------
def hms_time(text):
    """HEC-HMS writes times like '31Oct2026, 04:15' (and midnight as '24:00' of the day before)."""
    day, clock = [x.strip() for x in text.split(",")]
    extra = pd.Timedelta(0)
    if clock == "24:00":
        clock, extra = "00:00", pd.Timedelta(days=1)
    return pd.to_datetime(day + " " + clock, format="%d%b%Y %H:%M") + extra


def read_peaks(folder, elements=PLACES):
    """The highest flow of each element and when (UTC), from the run's summary file."""
    root = ET.parse(pathlib.Path(folder) / "results" / "RUN_Run_1.results").getroot()
    rows = []
    for element in root.iter("BasinElement"):
        name = element.get("name")
        if name not in elements:
            continue
        stats = {m.get("type"): m.get("value") for m in element.iter("StatisticMeasure")}
        rows.append({
            "element": name,
            "place": PLACES.get(name, name),
            "peak_m3s": round(float(stats["Outflow Maximum"]), 1),
            "peak_time": hms_time(stats["Outflow Maximum Time"]),
        })
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------------------------
# 5. The flow lines and the database
# ---------------------------------------------------------------------------------------------
def read_flows():
    """The live system's flow every 15 minutes at the five places, for the same forecast (28 Oct 2026, 06 UTC)."""
    flows = pd.read_csv(DATA / "live" / "live_output_28_Oct_2026_06UTC.csv", parse_dates=["time"])
    return flows[["place", "time", "flow_m3s"]]


def save_flows(db, flows):
    """The 72 forecast hours into forecast_output. Delete this cycle first, then add: like the live system."""
    out = flows[flows["time"] >= pd.Timestamp(CYCLE)].copy()     # only the forecast, not the warm-up
    out.insert(0, "cycle", CYCLE)
    db.execute("CREATE TABLE IF NOT EXISTS forecast_output (cycle TEXT, place TEXT, time TIMESTAMP, flow_m3s REAL)")
    db.execute("DELETE FROM forecast_output WHERE cycle = ?", [CYCLE])
    out.to_sql("forecast_output", db, if_exists="append", index=False)
    db.commit()
    return len(out)
