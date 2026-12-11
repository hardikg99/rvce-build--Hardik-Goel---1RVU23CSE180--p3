# P3 – Late Delivery Report

## 1. How to run

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the application:

```bash
streamlit run app.py
```

Run the processing validation:

```bash
python test_processor.py
```

## 2. Assumptions I made

Refer to `ASSUMPTIONS.md` for all five documented assumptions.

- Holiday deadlines are moved to the next non-holiday calendar day.
- Undelivered shipments past the adjusted deadline are classified as breached.
- Reporting cutoff: 8 December 2026, 23:59:59.
- SF4103 is excluded from SLA calculations and flagged as invalid.
- Slash-separated timestamps use DD/MM/YYYY HH:MM.

## 3. One thing the AI got wrong and how I caught it

The initial implementation used a direct None comparison for missing delivery timestamps. Pandas represents missing datetime values using NaT.

I identified this by inspecting the processing output and corrected it using pd.isna().

## 4. One bug I hit and how I fixed it

The dataset contained multiple timestamp formats. I implemented a reusable timestamp parsing function to support both YYYY-MM-DD HH:MM and DD/MM/YYYY HH:MM.

I verified the correction by running the processing script and inspecting the parsed records.

## 5. What I would do with more time

- Add automated unit tests using pytest.
- Add more detailed shipment status categorization.
- Improve dashboard visualizations.
- Add additional filtering options.
- Improve logging and data validation.