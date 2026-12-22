A baby born in Hawaii in 2022 could expect to live to 80, almost eight years longer than one born in West Virginia. This dataset gives life expectancy at birth and at 65 for every US state and the District of Columbia, for men and women, each year from 2018 to 2022, with national figures up to 2024.

Updated annually, when the CDC publishes new state tables (see Upkeep). The state tables for 2022, published in December 2025, were still the newest in December 2026.

## What stands out

- **The lowest figures are in the South.** After West Virginia (72 years) come Mississippi, Kentucky, Louisiana and Alabama.
- **Men in some states outlive women in others.** In 2022 men in Massachusetts had a life expectancy of 77, and women in West Virginia 75. Men in about 20 states were ahead of West Virginia's women.
- **By 2022 no state was back to its 2019 level.** New Mexico was furthest behind, by 2.4 years. Rhode Island was closest, within a quarter of a year, which is small enough to be chance.
- **The pandemic years hit states at different times.** New York fell furthest in 2020, by 2.9 years, and then began to recover. In most states 2021 was worse than 2020.
- **The gap between states widened, then narrowed.** The highest and lowest states were 6.5 years apart in 2019, 9 in 2021 and just under 8 in 2022.

The country as a whole has since recovered: US life expectancy was 77.5 years in 2022 and 79.0 in 2024, just above 2019. State figures for those years are not out yet.

## Data

Life expectancy here is the average number of years a newborn would live if the death rates of that year lasted for life. It describes one year's death rates and does not predict how long today's babies will live.

- `data/life-expectancy.csv`: one row per year, state and sex, with standard errors. The District of Columbia is marked `district` in `area_type`, apart from the 50 states.
- `data/us.csv`: the national figures, 2018 to 2024.
- `data/life-tables.csv`: the full state tables for every age from 0 to 100.

[US historical mortality](https://datahub.io/core/us-historical-mortality) has national figures from 1900 to 2018, without states.

## Caveats

- **Small states are less certain.** Wyoming's 2022 figure is good to about 0.4 years either way, California's to about 0.05. Don't read much into close rankings.
- **Population counts changed in 2021.** All five years use the same method, but from 2021 the CDC used population estimates partly based on the 2020 census. Some of the change from 2020 to 2021 could come from that.
- **Nothing before 2018 is included.** The CDC's earlier state figures cover several years at a time (2010 to 2015, for example), so they don't compare directly with single years.
- **One source file has an error.** The 2019 file for Indiana gives standard errors for men and women that are too small. We use the printed report's instead, at birth and at 65, and leave other ages blank. The life expectancies are not affected.

## Source and licence

Source: CDC, National Center for Health Statistics: [U.S. State Life Tables, 2022](https://www.cdc.gov/nchs/data/nvsr/nvsr74/nvsr74-12.pdf), four earlier reports in the series, and the [national life tables](https://www.cdc.gov/nchs/data/nvsr/nvsr75/nvsr75-05.pdf). The figures come from the [Excel files behind the reports](https://ftp.cdc.gov/pub/Health_Statistics/NCHS/Publications/NVSR/), free there, retrieved 23 December 2026.

Licence: US public domain. The [CDC's terms](https://www.cdc.gov/other/agencymaterials.html) say: "Most of the information on the CDC and ATSDR websites is not subject to copyright, is in the public domain, and may be freely used or reproduced without obtaining copyright permission." This copy is not endorsed by the CDC, HHS or the US government.

## Upkeep

Living: a [GitHub Actions workflow](https://github.com/datasets/us-life-expectancy-by-state/blob/main/.github/workflows/update.yml) looks for new or changed tables on the 11th of every other month. The build stops if a state, year, sex or age is missing, a table disagrees with itself, or the national figure falls outside the range of the states. By hand: run `scripts/fetch.py`, then `scripts/build.py` (Python 3).
