# F1 pit strategy: notes

Main question: how much time did teams lose by pitting on the wrong lap?

Write answers in your own words. These become your write-up and interview prep.

## Before looking at data
1. Fuel burns off while tires wear out. What does each do to lap time?
   - Tire wear increases lap time, while fuel burn decreases it (due to reduced weight).
   - If lap times stay flat, that doesn't prove the tires didn't wear. More than one variable plays a role in lap time, so their effects could be cancelling each other out.
2. Both change every lap. How could you tell them apart?
   - At a pit stop, tire age gets reset to zero, but the amount of fuel in the car continues to decline.
   - Example: lap 19 (tire age 19) vs lap 22 (tire age 2), with a stop on lap 20. If lap 22 is much faster, the massive change in tire wear is playing a big role.
3. Which laps should be left out, and why?
   - Laps when you pit (in and out laps): they add the time going in and out of the pit lane, plus the stop time. That can vary based on how fast the crew is. Fuel burn and tire wear might change on those laps too.
   - Start lap: slower because people are just getting off the line.
   - Safety cars and red flags, or rain when they must do race laps behind the safety car.
   - A crash or incident with another driver: might damage tires and/or slow drivers down.

## Setup
- Why keep both `pyproject.toml` and `uv.lock`? `pyproject.toml` can use newer versions of a library, while `uv.lock` can't. `uv.lock` makes sure one exact version of the library is being used.

## Stage 1: one race (Bahrain 2024)
- What is one row?
  - Laps table: one row = one lap of the 2024 Bahrain GP by one driver.
  - Stints table: one row = one stint on a set of tires for one driver.
- Which columns do I need from laps? Driver number, lap number, lap duration, whether it is an out lap, and possibly sector times.
- In laps: use the lap right before an out lap.
- Tire age at a given lap = (lap - lap_start) + tyre_age_at_start
- How many laps did each rule remove?
  - Start laps: 20. Out laps: 43. In laps: 43. One lap broke two rules (car 27 pitted on lap 1), so 105 are left out and 1,024 of 1,129 are usable.
- What must always be true about the lap table?
  - Tire age should never be less than zero.
  - No laps or drivers should be missing.
  - One row for one lap per driver.
- Prediction before plotting: lap time goes up during each stint, drops a lot once you pit, then goes up again. But the overall trend of lap time is down (faster).
- First plot (Norris, usable laps, colored by stint): lap time drops after each stop, but within each stint, lap time increases. This matches the prediction.
- Norris's stints 2 and 3 were both on new hard tires, but stint 3 was about 1.2 s a lap faster on average. That is because the car is holding less fuel later in the race.
- The climb within a stint shows less than all of the tire wear, because fuel is being burned in that period too.
- Something else that could have made stint 3 faster (not tested yet): drivers weren't so bunched up, so they were in clear air, allowing them to go faster.
- Rough estimate by hand (Norris only, stints 2 and 3, both hard tires):
  - Fuel: about 0.07 s per lap faster (1.4 s over 20 laps at the same tire age). A different type of tire might wear differently, so this only compares hards to hards.
  - Tire wear: about 0.1 s per lap slower (0.03 s climb in stint 2 + 0.07 s hidden by fuel).
  - Fuel's effect is smaller than tire wear.
- If clear air also helped stint 3, the 0.07 for fuel is too big, and the tire wear estimate decreases too. Made-up example: if 0.4 s of the 1.4 s was clear air, fuel would be 1 s / 20 laps = 0.05 s per lap.
- Plot of all 20 drivers: they have different stints, but follow the same general pattern as Norris.
- Slow laps that stood out: driver 2 on lap 54 (stint 4) and driver 22 on lap 52 (stint 3). First guess was a crash, but the race messages show both had a blue flag on that lap (being lapped by a faster car).
- What surprised me?

## Decisions log
| Date | Decision | Why |
|---|---|---|
| 2026-12-26 | Use OpenF1 for the race data. Also considered: FastF1. | FastF1 now needs a paid F1TV subscription for most of its data, and I didn't want to pay for it. |
| 2026-12-26 | One download function that works for any OpenF1 table. Also considered: one function per table, or a mix. | It is more universal for the future. |
| 2026-12-26 | (Changed, see next row) Save downloaded tables as CSV. Also considered: JSON, Parquet. | It is the easiest to view in Sheets etc. if someone just wants to look at the raw data. |
| 2026-12-26 | Switch from CSV to JSON for saved tables. Also considered: dropping the list columns, turning the lists into text, Parquet. | The laps table has three columns that hold lists, which CSV can't store. We need a file structure that can handle lists, without needing to format the CSV weirdly. |
| 2026-12-27 | Name saved files with the table, location, year and session name, like `laps_Sakhir_2024_Race.json`. Also considered: session key only, like `laps_9472.json`. | The data is easier to organize, and a user, programmer or whoever can read the name and know where all of the data is. |
| 2026-12-27 | Include sample races in the Git repo (maybe 4-5). Also considered: leaving all data out, or putting all of it in. | People can reproduce it and see how it works, but they can also rerun the function and download their own races. |
| 2026-12-27 | Keep sector times in the lap table. Also considered: leaving them out and using only lap duration. | They could tell us things about the track, like which sectors are more high deg than others, if the drop off in lap time is bigger in one sector percentage-wise. |
| 2026-12-27 | Flag laps with one true/false column per rule. If all of them are false, the lap is usable. Also considered: a single `reason` column with text. | It would be hard to standardize strings with reasons. Better to encode it so it can be used later. |
| 2026-12-27 | Count each driver's last lap as not an in lap (`is_in_lap` = false), unless it is a special case. Also considered: true. | On their last lap, they didn't come in. |
| 2026-12-27 | (Changed, see next row) Use JSON to pass the finished lap table from Python to R. Also considered: CSV, Parquet. | That's how all the tables are written from earlier. |
| 2026-12-27 | Save the finished lap table as CSV for R. The raw tables stay JSON. Also considered: JSON, Parquet. | I have experience using CSV in R from classes before, and I don't need to add an extra package if I don't want to. |
| 2026-12-29 | Mark blue flag laps with their own column, but keep them usable, and fit the model twice (with and without them). Also considered: leaving them out, leaving out any very slow lap, or keeping them unmarked. | They still contribute to tire deg, but they are outliers, so not a good teller of trend. It is a moment of slowness, not a whole slow lap like a safety car, and less slow than a pit stop. Fitting twice shows if blue flags had any major effect. |
