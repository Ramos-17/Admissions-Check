from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text

from database import get_db
router = APIRouter()

@router.get("/reports/billing")
def billing_report(db: Session = Depends(get_db)):   # open the database
    query = text("""
        SELECT insurance_provider,
               COUNT(*) AS admissions,
               SUM(bill) AS total_bill
        FROM admissions
        GROUP BY insurance_provider
        ORDER BY total_bill DESC
    """)
    rows = db.execute(query).mappings().all()        # run it, get the rows
    return [dict(row) for row in rows]               # send them back as JSON

@router.get("/reports/rejected")
def rejected_report(db: Session = Depends(get_db)):
    query = text("""
        SELECT reason,
               COUNT(*) AS total_rejections
        FROM rejected_rows
        GROUP BY reason
        ORDER BY total_rejections DESC
    """)
    rows = db.execute(query).mappings().all()
    return [dict(row) for row in rows]

@router.get("/reports/stay")
def stay_report(db: Session = Depends(get_db)):
    query = text("""
        SELECT medical_condition, COUNT(*) AS number_of_admissions, ROUND(AVG(discharged - admitted), 1) AS avg_days
        FROM admissions
        GROUP BY medical_condition
        ORDER BY avg_days DESC
    """)
    rows = db.execute(query).mappings().all()
    return [dict(row) for row in rows]
