# Data sources

## sg_car_registrations.csv

Contains information from [Monthly New Registration of Cars by Make](https://data.gov.sg/datasets/d_d3f4d708e1d0a37b4365414e2fad3a07/view), published by Singapore's Land Transport Authority, accessed on 27 December 2026 from data.gov.sg and made available under the terms of the [Open Data Licence version 1.0](https://data.gov.sg/open-data-licence). The Authority does not endorse this project.

| Column | Meaning |
|---|---|
| `month` | Month of registration, 2016-01 to 2025-05 |
| `make` | Car make, with spelling variants joined |
| `fuel` | Petrol, Diesel, Hybrid, Electric, or Not split out |
| `body` | Body type, with the source's three names for MPVs and station wagons joined |
| `registrations` | New cars registered |

Changes made by `fetch_registrations.py`: importer types are added together, combinations with zero cars are dropped, and makes, fuels and body types are renamed as above. No counts are estimated.

## sg_permit_rounds.csv

Contains information from [COE Bidding Results / Prices](https://data.gov.sg/datasets/d_69b3380ad7e51aff3a7dcc84eba52b8a/view), published by Singapore's Land Transport Authority, accessed on 27 December 2026 from data.gov.sg under the same Open Data Licence.

| Column | Meaning |
|---|---|
| `month`, `round` | Bidding month, 2010-01 to 2026-12, and round 1 or 2 |
| `category` | A (smaller cars), B (larger cars) or E (any vehicle except a motorcycle) |
| `permits` | Permits on offer |
| `bids` | Bids received |
| `price` | The price every winner pays, in Singapore dollars |

Goods vehicle and motorcycle permits are left out. There were no rounds from April to June 2020. The line between A and B moved for electric cars in May 2022, so prices before and after are not fully alike.

## sg_monthly_counts.csv

Contains information from [New Registration Of Motor Vehicles Under Vehicle Quota System, Monthly](https://data.gov.sg/datasets/d_529752a3d78beb78bd4f38e3be37f1b6/view), published by the Singapore Department of Statistics with Land Transport Authority figures, accessed on 28 December 2026 from data.gov.sg under the same Open Data Licence.

| Column | Meaning |
|---|---|
| `month` | Month of registration, 2016-01 to 2026-01 |
| `category_a`, `category_b` | New cars registered with each permit category |

It has no makes, so it is used only for monthly totals. In the months both files cover, A and B together are within 4% of the count by make, and 0.5% lower in total.

## classic_car_sales.xlsx

A practice workbook that came with this project's training brief (`reference/training-brief.pdf`). Who made it, and whether the sales are real, is not recorded. Neither is the currency. Treat it as an example.

The dashboard uses make, model, country, month, body type, sale price, car cost, discount, delivery, spare parts and labour. It does not use or publish client names. 44 sales have a negative delivery charge (-50 or -75), which is kept as a credit.
