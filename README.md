# Admissions Check

A web app that checks a CSV of hospital admissions, saves the good rows to PostgreSQL, records why the bad rows were rejected, and shows simple reports.

**The data is synthetic. It does not contain any real patients.** This is a learning project, and its reports are not real medical findings.

## The problem

Hospital data often comes in messy. A file can have missing values, negative bills, impossible dates, or the same admission listed twice.

If those rows go into the database, the reports are wrong. A duplicate admission is counted twice, and a negative bill lowers the total. This app checks every row before saving it, and keeps a record of what it rejected and why.

## Screenshots

_Screenshots will go here._

<!--
Save the images in docs/, then replace the line above with:
![Upload results](docs/upload.png)
![Report table](docs/report.png)
-->

## Features

- Upload a CSV of admissions from a web page.
- Check every row for missing values, invalid ages, dates and bills, and duplicates.
- Save rejected rows with the row number, the reason, and the original data.
- See how many rows were saved and rejected after each upload.
- View three reports: billing by insurance provider, length of stay by condition, and rejected rows by reason.
- Download any report as a CSV.
- Show a clear error if the file is missing columns or is not UTF-8.

## Tech stack

| Part | Tools |
|---|---|
| Backend | Python, FastAPI |
| Database | PostgreSQL, with plain SQL run through SQLAlchemy and psycopg |
| Frontend | React, TypeScript, Vite |
| Data check | pandas |
| Tests | unittest, FastAPI TestClient |

## How it works

1. **Upload.** The user picks a CSV on the web page. The backend checks that it is UTF-8 and has all the required columns. If not, it returns an error and saves nothing.
2. **Convert.** Text is turned into real types: dates, a whole number for age, and a decimal for the bill. A row that cannot be converted is rejected.
3. **Check.** Each converted row must pass these rules:
   - No missing values. Only the discharge date can be blank, which means the patient is still admitted.
   - The age is from 0 to 120.
   - The bill is a valid number, is not negative, and fits in the database column.
   - The discharge date is not before the admission date.
   - The row is not a duplicate of an earlier row in the same file.
4. **Save.** Good rows go to `admissions`. Bad rows go to `rejected_rows`. Everything is committed together at the end, so if the upload crashes partway, none of it is saved.
5. **Report.** SQL queries group the saved rows, and the web page shows the results in a table.

## Database tables

The tables are defined in [schema.sql](schema.sql).

| Table | What it stores |
|---|---|
| `admissions` | One row per accepted admission: name, admission and discharge dates, bill, age, gender, medical condition, insurance provider, admission type, medication, and test results |
| `rejected_rows` | One row per rejected CSV row: its row number in the file, the reason, and the original data |

## API routes

| Method | Route | What it does |
|---|---|---|
| GET | `/` | Returns a message to show the API is running |
| POST | `/upload` | Checks and saves a CSV, then returns the saved and rejected counts |
| GET | `/reports/billing` | Number of admissions and total bill for each insurance provider |
| GET | `/reports/stay` | Number of admissions and average days in hospital for each medical condition |
| GET | `/reports/rejected` | Number of rejected rows for each reason |

FastAPI also creates interactive docs at `/docs`.

## What I found

The dataset has 55,500 rows. The number of duplicates depends on which columns are compared:

| Columns compared | Duplicates |
|---|---|
| Every column | 534 |
| Name, admission date, discharge date, and bill | 5,500 |

The other 4,966 rows matched an earlier row on everything except age. Even the doctor, hospital, and room number were the same. The ages were never more than 5 years apart. I decided these were the same admission with an inconsistent age, not different people.

**How the app handles them:** it compares only the name, both dates, and the bill. It saves the first row it sees and rejects the later one as "Duplicate entry". The rejected row is kept in `rejected_rows`, so nothing is lost. The app cannot tell which age is correct, so it keeps the age from the first row.

Results for the full file:

| Result | Rows |
|---|---|
| Saved | 49,904 |
| Rejected: duplicate entry | 5,488 |
| Rejected: negative billing amount | 108 |

The app reports 5,488 duplicates instead of 5,500 because it checks for negative bills first. The other 12 duplicates had negative bills, so they were rejected for that reason.

[pd_confirmation.py](pd_confirmation.py) repeats the duplicate counts with pandas.

## How to run it locally

You need Python, Node.js, and a running PostgreSQL server. I built it with Python 3.13, Node.js 22, and PostgreSQL 15.

### 1. Get the code

```bash
git clone https://github.com/Ramos-17/Admissions-Check.git
cd Admissions-Check
```

### 2. Create the database

```bash
createdb admissions_check
psql -d admissions_check -f schema.sql
```

### 3. Set the environment variable

Create a file named `.env` in the main folder. Replace the username and password with your own:

```
DATABASE_URL=postgresql+psycopg://your_username:your_password@localhost:5432/admissions_check
```

Git ignores this file. Do not commit it.

### 4. Start the backend

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
fastapi dev main.py
```

The API runs at http://127.0.0.1:8000.

### 5. Start the frontend

In a second terminal, from the main folder:

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173.

### 6. Upload a CSV

The dataset is not included in this repo. To try the app, save this as `sample.csv` and upload it:

```csv
Name,Age,Gender,Medical Condition,Date of Admission,Insurance Provider,Billing Amount,Admission Type,Discharge Date,Medication,Test Results
Ana Lopez,34,Female,Asthma,2026-01-01,Aetna,1500.50,Urgent,2026-01-05,Aspirin,Normal
Ben Cruz,51,Male,Diabetes,2026-02-10,Cigna,820.00,Elective,,Lipitor,Abnormal
Cara Diaz,29,Female,Obesity,2026-03-08,Medicare,430.25,Emergency,2026-03-02,Ibuprofen,Normal
Ana Lopez,36,Female,Asthma,2026-01-01,Aetna,1500.50,Urgent,2026-01-05,Aspirin,Normal
```

It should save 2 rows and reject 2. Cara's discharge date is before her admission date. The second Ana Lopez row is a duplicate with a different age.

Column names must match exactly. Dates use the `YYYY-MM-DD` format. Extra columns are ignored.

### Run the tests

The tests need the database and the `.env` file. They undo their changes, so no test rows are kept.

```bash
python test.py
```

## Next steps

- Add an `uploads` table with the file name and upload time, so reports can be shown for one upload.
- Detect a file that was already uploaded. Duplicates are only checked within one file right now, so uploading the same file twice saves its rows twice.
- Add more tables and reports that use `JOIN`.
- Add a report by age group using `CASE WHEN`.
- Clean up name capitalization. Names are saved as they appear in the file, such as "Bobby JacksOn".
- Add tests for the report routes.
