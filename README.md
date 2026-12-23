At 2024 death rates, a baby born in New Jersey would live to 81 on average, and one born in Mississippi to 74. This dataset gives life expectancy at birth and at 65 for every US state and the District of Columbia, for men and women, each year from 2018 to 2024.

Updated annually, when the CDC publishes new state tables (see Upkeep). The 2024 tables came out on 30 November 2026.

## What stands out

- **The lowest figures are in the South.** Mississippi (74 years) and West Virginia (75) come last, followed by Alabama, Oklahoma and Arkansas. New Jersey and Massachusetts are level at the top.
- **Recovery since 2019 is split.** By 2024, 14 states were clearly above their 2019 life expectancy and 14 clearly below. The other 22 are too close to call, and with 50 states tested, two or three of the 28 may be chance. New Jersey gained most, about a year. Alaska and Oregon were almost a year short.
- **Men in some states outlive women in others.** At 2024 death rates, men in Massachusetts live to 79 on average and women in West Virginia to 77. Men in more than a dozen states are ahead of West Virginia's women.
- **The pandemic years hit states at different times.** New York fell furthest in 2020, by 2.9 years, then began to recover. In most states 2021 was worse: New Mexico was by then down almost four years.
- **Hawaii no longer leads.** It had the highest figure every year from 2018 to 2022, and was fourth in 2024.

For the country as a whole, life expectancy was 79.0 years in 2024, just above 2019.

## Data

Life expectancy here is the average number of years a newborn would live if the death rates of that year lasted for life. It is not a forecast.

- `data/life-expectancy.csv`: one row per year, state and sex, with standard errors. The District of Columbia is marked `district` in `area_type`, apart from the 50 states.
- `data/us.csv`: the national figures, 2018 to 2024.
- `data/life-tables.csv`: the full state tables for every age from 0 to 100.

[US historical mortality](https://datahub.io/core/us-historical-mortality) has national figures from 1900 to 2018, without states.

## Caveats

- **Comparisons with 2019 need care.** From 2021 the CDC used population estimates partly based on the 2020 census; 2018 to 2020 rest on the 2010 census. The standard errors don't allow for that change.
- **Small states are less certain.** Wyoming's 2024 figure is good to about 0.4 years either way, California's to about 0.04. "Clearly" above or below means a difference larger than chance would explain (a 95% test).
- **2023 and 2024 were published differently.** They use final death counts and the same method, but came with working papers, which get scientific review but not the CDC's usual editorial one.
- **Nothing before 2018 is included.** The CDC's earlier state figures cover several years at a time, so they don't compare directly.
- **One source file has an error.** The 2019 Indiana file gives standard errors for men and women that are too small. We use the printed report's, at birth and at 65, and leave other ages blank.

## Source and licence

Source: CDC, National Center for Health Statistics: state life tables for [2024](https://www.cdc.gov/nchs/data/nvss/2024-us-state-life-tables-methodology.pdf), [2022](https://www.cdc.gov/nchs/data/nvsr/nvsr74/nvsr74-12.pdf) and other years, listed on its [life expectancy page](https://www.cdc.gov/nchs/nvss/life-expectancy.htm). The figures come from the Excel files on the CDC's server ([to 2022](https://ftp.cdc.gov/pub/Health_Statistics/NCHS/Publications/NVSR/), [from 2023](https://ftp.cdc.gov/pub/Health_Statistics/NCHS/nvss/life-expectancy/)), free there, retrieved 23 December 2026.

Licence: US public domain. The [CDC's terms](https://www.cdc.gov/other/agencymaterials.html) say: "Most of the information on the CDC and ATSDR websites is not subject to copyright, is in the public domain, and may be freely used or reproduced without obtaining copyright permission." This copy is not endorsed by the CDC, HHS or the US government.

## Upkeep

Living: a [GitHub Actions workflow](https://github.com/datasets/us-life-expectancy-by-state/blob/main/.github/workflows/update.yml) looks in both places for new or changed tables on the 11th of every other month. The build stops if a state, year, sex or age is missing, or a table disagrees with itself. By hand: run `scripts/fetch.py`, then `scripts/build.py` (Python 3).
