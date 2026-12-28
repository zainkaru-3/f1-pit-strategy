library(tidyverse)
library(ggplot2)
setwd("~/Desktop/Professional/Projects/f1-pit-strategy")
laps = read_csv("data/clean_laps_9472.csv")
glimpse(laps)

norris <- laps |> 
  filter(driver_number == 4, is_usable)

ggplot(norris, aes(x = lap_number, y = lap_duration, color = factor(stint_number))) + geom_point()


