import unittest
from datetime import date
from decimal import Decimal

from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.orm import Session

from database import engine, get_db
from main import app

client = TestClient(app)

HEADER = (
    "Name,Date of Admission,Discharge Date,Billing Amount,Age,Gender,"
    "Medical Condition,Insurance Provider,Admission Type,Medication,Test Results\n"
)
# The seven columns after the bill, for tests that don't care about them
DETAILS = ",34,Female,Asthma,Aetna,Urgent,Aspirin,Normal\n"
GOOD_ROW = "Ana Lopez,2026-01-01,2026-01-05,1500.50" + DETAILS


def upload_csv(rows):
    """Upload a CSV made of HEADER + rows and return the JSON response."""
    content = (HEADER + rows).encode("utf-8")
    response = client.post("/upload", files={"file": ("test.csv", content)})
    return response.json()


class TestUpload(unittest.TestCase):
    def setUp(self):
        # Run each test in a transaction that is undone at the end,
        # so test rows never stay in the real database.
        self.connection = engine.connect()
        self.addCleanup(self.connection.close)
        transaction = self.connection.begin()
        self.addCleanup(transaction.rollback)
        self.db = Session(
            bind=self.connection, join_transaction_mode="create_savepoint"
        )
        self.addCleanup(self.db.close)
        app.dependency_overrides[get_db] = lambda: self.db
        self.addCleanup(app.dependency_overrides.clear)

    def newest(self, query):
        return tuple(self.db.execute(text(query)).first())

    def test_valid_row_is_written_to_admissions(self):
        upload_csv(GOOD_ROW)
        row = self.newest(
            "SELECT name, admitted, discharged, bill, age, gender, medical_condition,"
            " insurance_provider, admission_type, medication, test_results"
            " FROM admissions ORDER BY id DESC LIMIT 1"
        )
        self.assertEqual(
            row,
            ("Ana Lopez", date(2026, 1, 1), date(2026, 1, 5), Decimal("1500.50"),
             34, "Female", "Asthma", "Aetna", "Urgent", "Aspirin", "Normal"),
        )

    def test_bad_row_is_written_to_rejected_rows(self):
        upload_csv(GOOD_ROW + "Ben Cruz,2026-01-01,2026-01-05,-20" + DETAILS)
        row = self.newest(
            "SELECT row_number, reason FROM rejected_rows ORDER BY id DESC LIMIT 1"
        )
        self.assertEqual(row, (3, "Negative billing amount"))

    def test_blank_discharge_date_is_saved_as_null(self):
        result = upload_csv("Ana Lopez,2026-01-01,,1500.50" + DETAILS)
        self.assertEqual(result, {"saved": 1, "rejected": 0})
        row = self.newest(
            "SELECT name, discharged FROM admissions ORDER BY id DESC LIMIT 1"
        )
        self.assertEqual(row, ("Ana Lopez", None))

    def test_invalid_discharge_date_is_rejected(self):
        result = upload_csv("Ana Lopez,2026-01-01,soon,1500.50" + DETAILS)
        self.assertEqual(result, {"saved": 0, "rejected": 1})

    def test_too_large_bill_is_rejected(self):
        result = upload_csv("Ana Lopez,2026-01-01,2026-01-05,100000000" + DETAILS)
        self.assertEqual(result, {"saved": 0, "rejected": 1})

    def test_valid_row_is_saved(self):
        self.assertEqual(upload_csv(GOOD_ROW), {"saved": 1, "rejected": 0})

    def test_missing_name_is_rejected(self):
        result = upload_csv(",2026-01-01,2026-01-05,1500.50" + DETAILS)
        self.assertEqual(result, {"saved": 0, "rejected": 1})

    def test_negative_bill_is_rejected(self):
        result = upload_csv("Ana Lopez,2026-01-01,2026-01-05,-20" + DETAILS)
        self.assertEqual(result, {"saved": 0, "rejected": 1})

    def test_discharge_before_admission_is_rejected(self):
        result = upload_csv("Ana Lopez,2026-01-05,2026-01-01,1500.50" + DETAILS)
        self.assertEqual(result, {"saved": 0, "rejected": 1})

    def test_invalid_bill_is_rejected(self):
        result = upload_csv("Ana Lopez,2026-01-01,2026-01-05,abc" + DETAILS)
        self.assertEqual(result, {"saved": 0, "rejected": 1})

    def test_duplicate_row_is_rejected(self):
        self.assertEqual(upload_csv(GOOD_ROW * 2), {"saved": 1, "rejected": 1})

    def test_row_with_missing_columns_is_rejected(self):
        result = upload_csv("Ana Lopez,2026-01-01\n")
        self.assertEqual(result, {"saved": 0, "rejected": 1})

    def test_excel_utf8_file_is_accepted(self):
        # Excel adds a hidden marker (BOM) to the start of UTF-8 CSV files
        content = (HEADER + GOOD_ROW).encode("utf-8-sig")
        response = client.post("/upload", files={"file": ("test.csv", content)})
        self.assertEqual(response.json(), {"saved": 1, "rejected": 0})

    def test_nan_bill_is_rejected(self):
        result = upload_csv("Ana Lopez,2026-01-01,2026-01-05,NaN" + DETAILS)
        self.assertEqual(result, {"saved": 0, "rejected": 1})

    def test_wrong_columns_returns_400(self):
        content = HEADER.replace("Medication,", "").encode("utf-8")
        response = client.post("/upload", files={"file": ("test.csv", content)})
        self.assertEqual(response.status_code, 400)
        self.assertEqual(
            response.json()["detail"],
            "Missing columns: Medication",
        )

    def test_empty_file_returns_400(self):
        response = client.post("/upload", files={"file": ("test.csv", b"")})
        self.assertEqual(response.status_code, 400)

    def test_non_utf8_file_returns_400(self):
        content = (HEADER + "José,2026-01-01,2026-01-05,1500.50" + DETAILS).encode("latin-1")
        response = client.post("/upload", files={"file": ("test.csv", content)})
        self.assertEqual(response.status_code, 400)
        self.assertIn("UTF-8", response.json()["detail"])

    def test_invalid_age_is_rejected(self):
        for age in ["abc", "-1", "121", ""]:
            with self.subTest(age=age):
                result = upload_csv(GOOD_ROW.replace(",34,", f",{age},"))
                self.assertEqual(result, {"saved": 0, "rejected": 1})

    def test_missing_medical_condition_is_rejected(self):
        result = upload_csv(GOOD_ROW.replace("Asthma", ""))
        self.assertEqual(result, {"saved": 0, "rejected": 1})

    def test_duplicate_check_ignores_age(self):
        result = upload_csv(GOOD_ROW + GOOD_ROW.replace(",34,", ",35,"))
        self.assertEqual(result, {"saved": 1, "rejected": 1})


if __name__ == "__main__":
    unittest.main()
