Alcohol killed 9,800 people in the UK in 2024, or 27 a day. That is the first fall in six years, but still 30% more than in 2019, before the pandemic. This is every year since 2001, by nation, English region, age, sex and how deprived an area is.

## What stands out

- **Northern Ireland has caught up with Scotland.** In 2006 Scotland's death rate was twice Northern Ireland's and nearly three times England's. Scotland's has since fallen by a quarter, while Northern Ireland's reached its highest yet in 2024. Both are now about 21 deaths per 100,000 people.
- **Men in England's poorest areas die from alcohol at four times the rate of men in the richest:** 36 per 100,000 against 9.
- **Men die at twice the rate of women,** in 2024 as in 2001.
- **The late fifties are the deadliest years.** The death rate peaks at ages 55 to 59 and is almost nil among people in their early twenties.
- **North East England matches Scotland,** at 21 per 100,000. London, the South East and the East have about half that.

## Data

- `data/nations.csv`: deaths and death rates for the UK and its four nations, by sex.
- `data/regions.csv`: the same for the nine regions of England.
- `data/ages.csv`: UK deaths by five-year age group and sex.
- `data/deprivation-england.csv`: England by how deprived the area is, since 2018.

## Caveats

- **The full toll is far higher.** These are only deaths wholly due to alcohol, mostly liver disease. [The Office for National Statistics says](https://www.ons.gov.uk/peoplepopulationandcommunity/birthsdeathsandmarriages/deaths/bulletins/alcoholspecificdeathsintheuk/latest) they are roughly a third of all the deaths alcohol plays a part in, such as cancers and heart disease.
- **Compare places by rate, not by number.** Rates allow for population and age. The age table is the exception: its rates are for each age group alone.
- **Years are when a death was registered,** which can be months after it happened.
- **Poorest and richest mean most and least deprived.** The official score covers jobs, health, housing and more as well as income. The areas were ranked afresh for 2024.
- **The UK rate for 2022 (16.6) looks too high:** the four nations' own rates point to about 15.4. We left it as published.
- **The four nations add up to slightly less than the UK,** by about 15 deaths a year.

## Source and licence

[Alcohol-specific deaths in the UK](https://www.ons.gov.uk/peoplepopulationandcommunity/birthsdeathsandmarriages/deaths/datasets/alcoholspecificdeathsintheuk), Office for National Statistics, with National Records of Scotland and the Northern Ireland Statistics and Research Agency. Source: Office for National Statistics licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). We turned its tables into one row per place, year and sex, and rounded rates to one decimal place.

## Upkeep

Updated annually: a job looks for the new workbook every month. Figures quoted here and in the chart text are for 2024 unless they say otherwise.
