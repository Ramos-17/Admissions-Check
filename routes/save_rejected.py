from sqlalchemy import text


def save_admission(db, row):                
    db.execute(text("""
        INSERT INTO admissions (
            name, admitted, discharged, bill, age, gender, medical_condition,
            insurance_provider, admission_type, medication, test_results
        )
        VALUES (
            :name, :admitted, :discharged, :bill, :age, :gender, :medical_condition,
            :insurance_provider, :admission_type, :medication, :test_results
        )
    """), row)                               


def save_rejected(db, number, reason, row): 
    db.execute(text("""
        INSERT INTO rejected_rows (row_number, reason, raw_data)
        VALUES (:number, :reason, :raw)
    """), {"number": number, "reason": reason, "raw": str(row)})