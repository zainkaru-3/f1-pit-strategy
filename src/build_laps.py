"""Build the finished lap table for one race and save it as a CSV."""

from laps import get_laps, flag_laps, flag_blue, check_laps

session_key = 9472

laps = get_laps(session_key)
laps = flag_laps(laps)
laps = flag_blue(laps, session_key)
laps = check_laps(laps)
laps.write_csv(f"data/clean_laps_{session_key}.csv")