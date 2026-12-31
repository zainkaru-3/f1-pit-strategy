library(tidyverse)
library(ggplot2)
setwd("~/Desktop/Professional/Projects/f1-pit-strategy")
laps = read_csv("data/clean_laps_9472.csv")
glimpse(laps)

laps_usable <- laps |> 
  filter(is_usable)

ggplot(laps_usable, aes(x = lap_number, y = lap_duration, color = factor(stint_number))) + geom_point() + facet_wrap(~driver_number)



