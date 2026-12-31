"""Stage 1: get one race and turn it into a clean lap table.

Skeleton only. You write the bodies. Docs: https://openf1.org/docs
"""

import requests
import polars as pl
from pathlib import Path
def fetch_table(table, session_key):
    """Return one OpenF1 table for one session, e.g. fetch_table("laps", 9472).

    If a saved copy exists in data/, read that. Otherwise download it and save it.
    """
    if table == "sessions": 
        path = f"data/{"sessions"}_{session_key}.json"
    else: 
        location = fetch_table("sessions", session_key).select(pl.col("location")).item()
        year = fetch_table("sessions", session_key).select(pl.col("year")).item()
        race_type = fetch_table("sessions", session_key).select(pl.col("session_name")).item()
        path = f"data/{table}_{location}_{year}_{race_type}.json"

    if Path(path).exists(): 
        return pl.read_json(path)
    else: 
        link = f"https://api.openf1.org/v1/{table}?session_key={session_key}"
    print("downloading", path)
    reply = requests.get(link)
    reply.raise_for_status()
    df = pl.DataFrame(reply.json())
    df.write_json(path)
    return df

    

def get_laps(session_key):
    """Return one row per driver per lap, keeping only the columns you need.

    Decide which columns matter and be ready to say why.
    """
    laps = fetch_table("laps", session_key)
    laps = laps.select(pl.col("driver_number"), pl.col("lap_number"), pl.col("lap_duration"), pl.col("is_pit_out_lap"), pl.col("duration_sector_1"), pl.col("duration_sector_2"), pl.col("duration_sector_3"), pl.col("date_start"))
    stints = fetch_table("stints", session_key)
    laps = laps.join(stints, on = "driver_number")
    laps = laps.filter(
        pl.col("lap_number") >= pl.col("lap_start"), 
        pl.col("lap_number") <= pl.col("lap_end")
    )
    laps = laps.with_columns((pl.col("lap_number") - pl.col("lap_start") + pl.col("tyre_age_at_start")).alias("tyre_age"))
    laps = laps.with_columns(pl.col("date_start").str.to_datetime(time_zone = "UTC"))
    return laps



def flag_laps(laps):
    """Add a column saying whether each lap is usable, and if not, why.

    Flag rows instead of deleting them, so you can count what each rule removes.
    """
    laps = laps.with_columns((pl.col("lap_number") == 1).alias("is_start_lap"))
    laps = laps.sort("lap_number").with_columns((pl.col("is_pit_out_lap").shift(-1).over("driver_number").fill_null(False)).alias("is_in_lap"))
    laps = laps.with_columns(~(pl.col("is_start_lap") | pl.col("is_pit_out_lap") | pl.col("is_in_lap")).alias("is_usable"))
    return laps


def check_laps(laps):
    """Raise an error if something is wrong with the table.

    What must always be true? Think: duplicates, missing times, lap counts.
    """
    if laps.select((pl.col("tyre_age") < 0).any()).item(): 
        raise ValueError("Tire age must be at least zero laps")
    if laps.select(pl.col("driver_number"), pl.col("lap_number")).is_duplicated().any():
        raise ValueError("One driver cannot drive the same lap twice.")
    counts = laps.group_by(pl.col("driver_number")).agg(pl.len().alias("n_rows"), pl.col("lap_number").max().alias("last_lap"))
    if counts.select((pl.col("n_rows") != pl.col("last_lap")).any()).item():
        raise ValueError("Lap data missing")
    return laps
    
def flag_blue(laps, session_key):
    race_control = fetch_table("race_control", session_key)
    race_control = race_control.filter(pl.col("flag") == "BLUE", pl.col("category") == "Flag").select(pl.col("driver_number"), pl.col("date"))
    race_control= race_control.with_columns(pl.col("date").str.to_datetime(time_zone = "UTC"))
    laps = laps.with_columns((pl.col("date_start") + pl.duration(seconds = pl.col("lap_duration"))).alias("date_end"))
    hits = laps.join(race_control, on = "driver_number")
    hits = hits.filter(pl.col("date") >= pl.col("date_start"), pl.col("date") <= pl.col("date_end"))
    hits = hits.select("lap_number", "driver_number").unique()
    hits = hits.with_columns(pl.lit(True).alias("is_blue_flag"))
    laps = laps.join(hits, on = ["lap_number", "driver_number"], how = "left").fill_null(False)
    return laps
