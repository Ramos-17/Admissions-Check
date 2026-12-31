import csv
import io
from datetime import date
from decimal import Decimal, InvalidOperation

from fastapi import APIRouter, Depends, HTTPException, UploadFile
from sqlalchemy.orm import Session

from database import get_db
from routes.save_rejected import save_admission, save_rejected

router = APIRouter()

REQUIRED_COLUMNS = [
    "Name", "Date of Admission", "Discharge Date", "Billing Amount",
    "Age", "Gender", "Medical Condition", "Insurance Provider",
    "Admission Type", "Medication", "Test Results",
]
MAX_AGE = 120
MAX_BILL = Decimal("99999999.99")  # largest value the bill column can hold

@router.post("/upload")
def upload(file: UploadFile, db: Session = Depends(get_db)):
    try:
        content = file.file.read().decode("utf-8-sig")
    except UnicodeDecodeError:
        raise HTTPException(
            status_code=400,
            detail="File is not UTF-8. In Excel, save it as 'CSV UTF-8'.",
        )

    rows = csv.DictReader(io.StringIO(content, newline=""))

    found = rows.fieldnames or []
    missing = [column for column in REQUIRED_COLUMNS if column not in found]
    if missing:
        raise HTTPException(
            status_code=400,
            detail=f"Missing columns: {', '.join(missing)}",
        )
    
    saved, rejected = 0, 0
    seen = set()
    for number, row in enumerate(rows, start=2):  # row 1 is the header
        try:
            clean = convert_row(row)              
        except (ValueError, TypeError, AttributeError, InvalidOperation):    
            save_rejected(db, number, "Invalid or missing age, date or billing amount", row)
            rejected += 1
            continue                              

        reason = find_problem(clean, seen)       
        if reason: 
            save_rejected(db, number, reason, row)
            rejected += 1
        else:
            save_admission(db, clean)
            saved += 1

    db.commit()
    return {"saved": saved, "rejected": rejected}

def convert_row(row):
    discharged = row["Discharge Date"].strip()
    return {
        "name": row["Name"].strip(),                             
        "admitted": date.fromisoformat(row["Date of Admission"]),   
        "discharged": date.fromisoformat(discharged) if discharged else None,  # blank = still admitted
        "bill": Decimal(row["Billing Amount"]),                     
        "age": int(row["Age"]),
        "gender": row["Gender"].strip(),
        "medical_condition": row["Medical Condition"].strip(),
        "insurance_provider": row["Insurance Provider"].strip(),
        "admission_type": row["Admission Type"].strip(),
        "medication": row["Medication"].strip(),
        "test_results": row["Test Results"].strip(),
    }

def find_problem(row, seen):
    for field, value in row.items():
        if field == "discharged":
            continue  # allowed to be blank
        if value is None or value == "":
            return f"Missing {field}"
        
    if not 0 <= row["age"] <= MAX_AGE:
        return "Invalid age"

    if not row["bill"].is_finite():
        return "Invalid billing amount"

    if row["bill"] < 0:
        return "Negative billing amount"

    if row["bill"] > MAX_BILL:
        return "Billing amount too large"
    
    if row["discharged"] and row["discharged"] < row["admitted"]:
        return "Discharge date before admission date"
    
    # Same person, dates and bill means the same admission
    key = (row["name"], row["admitted"], row["discharged"], row["bill"])
    if key in seen:
        return "Duplicate entry"
    seen.add(key)
    return None 
