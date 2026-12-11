"""
hms_run.py: run the Chukha model (HEC-HMS) from Python.

The same way as the live system:
    database (forecast_input)  ->  Forecast.dss  ->  HEC-HMS runs "Run 1"  ->  Run_1.dss  ->  flows  ->  database (forecast_output)

HEC-HMS has its own Python inside (Jython). We write a small script for it, and HEC-HMS runs it.
All times here are UTC.
"""
import os
import pathlib
import shutil
import sqlite3
import subprocess

import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE / "data"
MODEL = HERE / "model"        # the model files: never changed, every run uses a copy
RUNS = HERE / "runs"          # the copies
DB = HERE.parent / "hydro_lab.db"      # the labs' database (Labs 01 and 02 fill it)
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


def run_in_hms(hms, script, folder, name):
    """Save a small script in the folder and let HEC-HMS run it. Returns what HEC-HMS printed."""
    file = pathlib.Path(folder) / name
    file.write_text(script)
    result = subprocess.run([hms, "-s", str(file)], cwd=os.path.dirname(hms),
                            capture_output=True, text=True)
    return result.stdout + result.stderr


def slash(path):
    return str(path).replace("\\", "/")      # HEC-HMS's Python likes / in paths


# ---------------------------------------------------------------------------------------------
# 1. The input
# ---------------------------------------------------------------------------------------------
def open_db():
    """The labs' database. Lab 02 must have saved the forecast into it."""
    if not DB.exists():
        raise FileNotFoundError("No database at " + str(DB) + ". Run Labs 01 and 02 first (in the folder above).")
    return sqlite3.connect(DB)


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
# 2. Put the input into a copy of the model
# ---------------------------------------------------------------------------------------------
def prepare_model(hms, folder, inputs):
    """Copy the model, then write the run window (control file) and the input (Forecast.dss)."""
    folder = pathlib.Path(folder)
    if folder.exists():
        shutil.rmtree(folder)
    shutil.copytree(MODEL, folder)

    # HEC-HMS names each hour by its END: the hour 06:00-07:00 is "07:00"
    first = inputs["time"].min() + pd.Timedelta(hours=1)
    last = inputs["time"].max() + pd.Timedelta(hours=1)

    # the run window
    control = (
        "Control: Forecast\n"
        "     Time Zone ID: Asia/Calcutta\n"
        "     Time Zone GMT Offset: 19800000\n"
        f"     Start Date: {first.day} {first:%B %Y}\n"
        f"     Start Time: {first:%H:%M}\n"
        f"     End Date: {last.day} {last:%B %Y}\n"
        f"     End Time: {last:%H:%M}\n"
        "     Time Interval: 15\n"
        "End:\n"
    )
    (folder / "Control_1.control").write_text(control)

    # the input: one rain and one temperature series per sub-basin
    script = [
        "from hec.heclib.dss import HecDss",
        "from hec.io import TimeSeriesContainer",
        "from hec.heclib.util import HecTime",
        f'dss = HecDss.open("{slash(folder / "Forecast.dss")}")',
        "def put(name, values, units, kind):",
        "    ts = TimeSeriesContainer()",
        "    ts.fullName = name",
        "    ts.interval = 60",
        "    ts.values = values",
        "    ts.numberValues = len(values)",
        "    ts.units = units",
        "    ts.type = kind",
        "    start = HecTime()",
        f'    start.set("{first:%d%b%Y}", "{first:%H:%M}")',
        "    ts.startTime = start.value()",
        "    dss.put(ts)",
    ]
    for sb, part in inputs.groupby("subbasin"):
        script.append(f'put("//PPT SB-{sb}/PRECIP-INC//1HOUR/GAGE/", {part["rain_mm"].round(4).tolist()}, "MM", "PER-CUM")')
        script.append(f'put("//Temp SB-{sb}/TEMPERATURE//1HOUR/GAGE/", {part["temp_C"].round(2).tolist()}, "DEG C", "INST-VAL")')
    script += ["dss.done()", 'print("Input written.")']

    out = run_in_hms(hms, "\n".join(script), folder, "_write_input.py")
    if "Input written" not in out:
        raise RuntimeError("Writing Forecast.dss failed:\n" + out[-1500:])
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
    script = (
        "from hms.model import Project\n"
        f'project = Project.open("{slash(folder / "Chukka.hms")}")\n'
        'project.computeRun("Run 1")\n'
        "project.close()\n"
    )
    run_in_hms(hms, script, folder, "_run.py")
    log = (folder / "Run_1.log").read_text(errors="replace") if (folder / "Run_1.log").exists() else ""
    if "Finished computing" not in log or "\nERROR" in log:
        raise RuntimeError("The run failed. See " + str(folder / "Run_1.log"))
    return log


# ---------------------------------------------------------------------------------------------
# 4. The output
# ---------------------------------------------------------------------------------------------
def read_flows(hms, folder):
    """Flow every 15 minutes at the five places, from Run_1.dss."""
    folder = pathlib.Path(folder)
    script = (
        "from hec.heclib.dss import HecDss\n"
        f'dss = HecDss.open("{slash(folder / "Run_1.dss")}")\n'
        f'out = open("{slash(folder / "flows.csv")}", "w")\n'
        'out.write("element,minutes,flow_m3s\\n")\n'
        f"for e in {list(PLACES)}:\n"
        '    ts = dss.get("//" + e + "/FLOW//15MIN/RUN:Run 1/")\n'
        "    for i in range(ts.numberValues):\n"
        '        out.write("%s,%d,%.4f\\n" % (e, ts.times[i], ts.values[i]))\n'
        "out.close()\n"
        "dss.done()\n"
        'print("Flows read.")\n'
    )
    out = run_in_hms(hms, script, folder, "_read_flows.py")
    if "Flows read" not in out:
        raise RuntimeError("Reading Run_1.dss failed:\n" + out[-1500:])
    flows = pd.read_csv(folder / "flows.csv")
    flows["time"] = pd.Timestamp("1899-12-31") + pd.to_timedelta(flows["minutes"], unit="min")   # HEC-HMS counts minutes from 31 Dec 1899
    flows["place"] = flows["element"].map(PLACES)
    return flows[["place", "time", "flow_m3s"]]


def run_model(hms, name, inputs):
    """All in one: copy, input, run, output."""
    folder = prepare_model(hms, RUNS / name, inputs)
    compute(hms, folder)
    return read_flows(hms, folder)


# ---------------------------------------------------------------------------------------------
# 5. Into the database
# ---------------------------------------------------------------------------------------------
def save_flows(db, flows):
    """The 72 forecast hours into forecast_output. Delete this cycle first, then add: like the live system."""
    out = flows[flows["time"] >= pd.Timestamp(CYCLE)].copy()     # only the forecast, not the warm-up
    out.insert(0, "cycle", CYCLE)
    db.execute("CREATE TABLE IF NOT EXISTS forecast_output (cycle TEXT, place TEXT, time TIMESTAMP, flow_m3s REAL)")
    db.execute("DELETE FROM forecast_output WHERE cycle = ?", [CYCLE])
    out.to_sql("forecast_output", db, if_exists="append", index=False)
    db.commit()
    return len(out)
