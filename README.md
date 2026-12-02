# South India Smart Water Intelligence

Interactive academic prototype for district-level water supply and consumption analytics across Tamil Nadu, Telangana, Karnataka and Andhra Pradesh.

## Features
- State selector and district text search (Bengaluru/Bangalore aliases included).
- Supply, recorded consumption, supply-use gap and utilization metrics.
- Historical and weekly charts.
- 7, 14 or 30-day consumption forecast.
- Optional Chronos-T5-Small pretrained model; transparent statistical fallback if unavailable.
- What-if demand simulator.
- District comparison, insights and CSV forecast download.
- CSV upload for your own verified records.

## Important data warning
`data/demo_water_consumption.csv` contains **synthetic demonstration data only**. It is not official, live, surveyed or measured district data. To analyse actual district consumption, upload verified records. If a district has no records in the selected dataset, the app displays a no-data message instead of inventing real measurements.

## Run on Windows PowerShell
Use Python 3.10 or 3.11:

```powershell
cd path\to\South_India_Smart_Water_Intelligence
py -3.11 -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open the local address printed in the terminal (usually http://localhost:8501).

If PowerShell blocks activation:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

## Optional Chronos forecasting
The project works without Chronos. To try the pretrained Chronos-T5-Small model:
```powershell
python -m pip install torch chronos-forecasting
```
The first run may download model weights and can be slow on CPU. Chronos is a general pretrained time-series model, not specifically trained on municipal Indian water data. The app uses a clearly labelled statistical baseline if Chronos cannot be loaded.

## CSV format
Required exact columns:

| Column | Meaning | Example |
|---|---|---|
| date | Daily date | 2026-10-01 |
| state | State name | Tamil Nadu |
| district | District name | Chennai |
| water_supplied_mld | Daily supplied volume in MLD | 120.5 |
| water_consumed_mld | Daily recorded consumption in MLD | 98.2 |

Use consistent MLD units. At least 30–90 daily observations per district are recommended for more useful forecasts. The app averages duplicate records for the same date/state/district.

## Metric interpretation
- Supply-use gap = supplied water minus recorded consumed water.
- Utilization = recorded consumption / supplied water × 100.
- The gap is not automatically leakage or wastage. It can include real losses, apparent losses, authorized unbilled use, meter inaccuracies and data-quality differences.

## Project structure
```text
South_India_Smart_Water_Intelligence/
├── app.py
├── data_utils.py
├── forecasting.py
├── requirements.txt
├── README.md
├── .gitignore
└── data/
    ├── districts.json
    ├── demo_water_consumption.csv
    └── water_data_template.csv
```

## Academic workflow
1. Select a state and enter a district.
2. Validate the district and load its daily records.
3. Calculate supply, consumption, gap and utilization.
4. Forecast future consumption from historical time-series values.
5. Test a demand-change scenario.
6. Present insights with appropriate data-quality caveats.

**Project category:** Data Science / Time-Series Forecasting / Interactive Analytics.
