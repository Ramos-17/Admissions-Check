-- Creates the tables for Admissions Check.
-- Run with: psql -d Healthcare-Admissions -f schema.sql

CREATE TABLE IF NOT EXISTS admissions (
    id                 SERIAL PRIMARY KEY,
    name               TEXT NOT NULL,
    admitted           DATE NOT NULL,
    discharged         DATE,                    -- blank = still admitted
    bill               NUMERIC(10, 2) NOT NULL,
    age                INTEGER NOT NULL,
    gender             TEXT NOT NULL,
    medical_condition  TEXT NOT NULL,
    insurance_provider TEXT NOT NULL,
    admission_type     TEXT NOT NULL,
    medication         TEXT NOT NULL,
    test_results       TEXT NOT NULL
);

-- Rows from an uploaded CSV that failed a check
CREATE TABLE IF NOT EXISTS rejected_rows (
    id         SERIAL PRIMARY KEY,
    row_number INTEGER,                 -- row in the CSV (the header is row 1)
    reason     TEXT NOT NULL,
    raw_data   TEXT
);
