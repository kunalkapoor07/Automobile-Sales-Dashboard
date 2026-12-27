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

## classic_car_sales.xlsx

A practice workbook that came with this project's training brief (`reference/training-brief.pdf`). Who made it, and whether the sales are real, is not recorded. Neither is the currency. Treat it as an example.

The dashboard uses make, model, country, month, body type, sale price, car cost, discount, delivery, spare parts and labour. It does not use or publish client names. 44 sales have a negative delivery charge (-50 or -75), which is kept as a credit.
