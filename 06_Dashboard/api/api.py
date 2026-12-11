"""
The API for the dashboard: the same idea as Lab 05, saved as a file so that a web server can run it.

Start it in a terminal, in the folder 06_Dashboard\\api, with the .venv switched on:
    python -m uvicorn api:app --port 8000
Then try http://127.0.0.1:8000/docs in a browser.
"""
import json
import pathlib
import sqlite3

import pandas as pd
from fastapi import FastAPI, HTTPException

LABS = pathlib.Path(__file__).resolve().parents[2]      # the labs folder (two folders up)
DB = LABS / "hydro_lab.db"                               # the database of Labs 01, 02 and the model demo
MAPS = LABS / "data" / "maps"

# A table missing (an earlier lab not run)? Fill it from the saved copies, as in Labs 04 and 05.
con = sqlite3.connect(DB)
tables = pd.read_sql("SELECT name FROM sqlite_master", con)["name"].tolist()
for name in ["loggernet_data", "forecast_input", "forecast_output"]:
    if name not in tables:
        pd.read_csv(LABS / "data" / "database" / (name + ".csv")).to_sql(name, con, index=False)
con.close()


def ask(sql, values=()):
    con = sqlite3.connect(DB)
    table = pd.read_sql(sql, con, params=values)
    con.close()
    return table


app = FastAPI(title="Hydro lab API")


@app.get("/stations")
def stations():
    return ask("SELECT DISTINCT station FROM loggernet_data")["station"].tolist()


@app.get("/rain/{station}")
def rain(station: str):
    table = ask("SELECT DATE(time) AS day, SUM(rain_mm) AS rain_mm FROM loggernet_data WHERE station = ? GROUP BY day",
                [station])
    return table.to_dict(orient="records")


@app.get("/rain-per-day")
def rain_per_day():
    # one row per day, one column per rain gauge (full days only: 28 to 31 Oct)
    table = ask("""
        SELECT DATE(time) AS day, station, SUM(rain_mm) AS rain_mm
        FROM loggernet_data
        WHERE station IN ('Chapcha', 'Susuna', 'Watsachen') AND time >= '2026-10-28' AND time < '2026-11-01'
        GROUP BY day, station
    """)
    wide = table.pivot(index="day", columns="station", values="rain_mm").round(1).reset_index()
    return wide.to_dict(orient="records")


@app.get("/forecast/{place}")
def forecast(place: str):
    # the database keeps UTC; the dashboard shows Bhutan Time (+6 hours)
    table = ask("SELECT datetime(time, '+6 hours') AS time, flow_m3s FROM forecast_output WHERE place = ?", [place])
    return table.to_dict(orient="records")


@app.get("/warning")
def warning():
    peak = ask("SELECT MAX(flow_m3s) AS peak FROM forecast_output WHERE place = 'Chhukha dam'")["peak"][0]
    if peak >= 2000:
        status = "danger"
    elif peak >= 850:
        status = "warning"
    else:
        status = "normal"
    return {"dam_peak_m3s": round(float(peak), 1), "status": status}


@app.get("/forecast-rain")
def forecast_rain():
    # 72-hour forecast rain of each sub-basin, from the run the model used
    table = ask("""
        SELECT subbasin, ROUND(SUM(rain_mm), 1) AS rain_mm
        FROM forecast_input
        WHERE cycle = (SELECT MAX(cycle) FROM forecast_output)
        GROUP BY subbasin
    """)
    return table.to_dict(orient="records")


@app.get("/maps/{name}")
def maps(name: str):
    if name not in ["catchment", "subbasins", "rivers", "places"]:
        raise HTTPException(status_code=404, detail="No map called " + name)
    return json.loads((MAPS / (name + ".geojson")).read_text())
