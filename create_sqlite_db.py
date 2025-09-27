#!/usr/bin/env python3
"""
Simple SQLite database initialization script
"""

import sqlite3
from pathlib import Path

# Get the project root directory
PROJECT_ROOT = Path(__file__).parent
DB_PATH = PROJECT_ROOT / "data" / "hospital_readmission.db"

def create_database():
    """Create the SQLite database with schema and data."""
    
    # Remove existing database
    if DB_PATH.exists():
        DB_PATH.unlink()
    
    # Create connection
    conn = sqlite3.connect(str(DB_PATH))
    cursor = conn.cursor()
    
    # Enable foreign key constraints
    cursor.execute("PRAGMA foreign_keys = ON;")
    
    # Create tables
    print("Creating tables...")
    
    # patients table
    cursor.execute("""
        CREATE TABLE patients(
            patient_id INTEGER PRIMARY KEY AUTOINCREMENT,
            first_name VARCHAR(50),
            last_name VARCHAR(50),
            gender VARCHAR(50),
            date_of_birth DATE
        );
    """)
    
    # doctors table
    cursor.execute("""
        CREATE TABLE doctors (
            doctor_id INTEGER PRIMARY KEY AUTOINCREMENT,
            first_name VARCHAR(50),
            last_name VARCHAR(50),
            specialty VARCHAR(100),
            department VARCHAR(100)
        );
    """)
    
    # admissions table
    cursor.execute("""
        CREATE TABLE admissions(
            admission_id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id INTEGER,
            admission_date DATE,
            discharge_date DATE,
            readmitted BOOLEAN,
            length_of_stay INTEGER,
            FOREIGN KEY (patient_id) REFERENCES patients(patient_id)
        );
    """)
    
    # diagnoses table
    cursor.execute("""
        CREATE TABLE diagnoses (
            diagnosis_id INTEGER PRIMARY KEY AUTOINCREMENT,
            admission_id INTEGER,
            diagnosis_code VARCHAR(20),
            description TEXT,
            FOREIGN KEY (admission_id) REFERENCES admissions(admission_id)
        );
    """)
    
    # procedures table
    cursor.execute("""
        CREATE TABLE procedures (
            procedure_id INTEGER PRIMARY KEY AUTOINCREMENT,
            admission_id INTEGER,
            procedure_code VARCHAR(20),
            description TEXT,
            FOREIGN KEY (admission_id) REFERENCES admissions(admission_id)
        );
    """)
    
    # medications table
    cursor.execute("""
        CREATE TABLE medications (
            medication_id INTEGER PRIMARY KEY AUTOINCREMENT,
            admission_id INTEGER,
            medication_name VARCHAR(100),
            dosage VARCHAR(50),
            frequency VARCHAR(50),
            FOREIGN KEY (admission_id) REFERENCES admissions(admission_id)
        );
    """)
    
    # admission_doctors junction table
    cursor.execute("""
        CREATE TABLE admission_doctors(
            admission_id INTEGER,
            doctor_id INTEGER,
            role VARCHAR(50),
            PRIMARY KEY (admission_id, doctor_id),
            FOREIGN KEY (admission_id) REFERENCES admissions(admission_id),
            FOREIGN KEY (doctor_id) REFERENCES doctors(doctor_id)
        );
    """)
    
    print("Inserting data...")
    
    # Insert patients
    patients_data = [
        (1, 'Stephanie', 'Carter', 'Female', '1988-02-04'),
        (2, 'Justin', 'Howard', 'Male', '1966-06-10'),
        (3, 'Julie', 'Gonzales', 'Female', '1947-10-16'),
        (4, 'Kimberly', 'Boyd', 'Female', '1994-07-27'),
        (5, 'Wesley', 'Greer', 'Male', '1947-08-04'),
        (6, 'Jacob', 'Reid', 'Male', '1943-03-06'),
        (7, 'Jonathan', 'Williams', 'Male', '1976-11-12'),
        (8, 'Karen', 'Phillips', 'Female', '1981-07-23'),
        (9, 'Jeremy', 'Ford', 'Male', '1970-12-09'),
        (10, 'Ashley', 'Allen', 'Female', '1981-03-09'),
        (11, 'Sarah', 'Ward', 'Female', '1964-09-01'),
        (12, 'Matthew', 'Reed', 'Male', '1973-06-18'),
        (13, 'Dustin', 'Walker', 'Male', '1956-07-30'),
        (14, 'Michele', 'Martin', 'Female', '1970-12-10'),
        (15, 'Mark', 'Keller', 'Male', '1962-02-01'),
        (16, 'Dylan', 'Baker', 'Male', '1981-09-06'),
        (17, 'Joseph', 'Klein', 'Male', '1958-03-02'),
        (18, 'James', 'Robinson', 'Male', '1961-03-01'),
        (19, 'Erica', 'Fox', 'Female', '1956-04-18'),
        (20, 'Joshua', 'White', 'Male', '1950-12-13')
    ]
    
    cursor.executemany("""
        INSERT INTO patients (patient_id, first_name, last_name, gender, date_of_birth) 
        VALUES (?, ?, ?, ?, ?)
    """, patients_data)
    
    # Insert doctors
    doctors_data = [
        (1, 'Frank', 'Gray', 'Cardiology', 'Cardiology'),
        (2, 'Veronica', 'Bowman', 'Endocrinology', 'Endocrinology'),
        (3, 'Angela', 'Cohen', 'Oncology', 'Oncology'),
        (4, 'Megan', 'Parsons', 'General Medicine', 'General Medicine'),
        (5, 'Jeremy', 'Johnson', 'Pulmonology', 'Pulmonology'),
        (6, 'Leslie', 'Adams', 'Pulmonology', 'Pulmonology'),
        (7, 'Jason', 'Hahn', 'Endocrinology', 'Endocrinology'),
        (8, 'Nancy', 'Edwards', 'Endocrinology', 'Endocrinology'),
        (9, 'Diana', 'Foster', 'Pulmonology', 'Pulmonology'),
        (10, 'Robin', 'Ellis', 'Cardiology', 'Cardiology'),
        (11, 'Joseph', 'Wright', 'Cardiology', 'Cardiology'),
        (12, 'Anna', 'Baker', 'General Medicine', 'General Medicine'),
        (13, 'Brenda', 'Hurst', 'Cardiology', 'Cardiology'),
        (14, 'Reginald', 'Robinson', 'Pulmonology', 'Pulmonology'),
        (15, 'Whitney', 'Hicks', 'Pulmonology', 'Pulmonology'),
        (16, 'Christopher', 'Williams', 'Neurology', 'Neurology'),
        (17, 'Daniel', 'Burton', 'Pulmonology', 'Pulmonology'),
        (18, 'Laura', 'Henderson', 'Cardiology', 'Cardiology'),
        (19, 'Bryan', 'James', 'Oncology', 'Oncology'),
        (20, 'Wendy', 'Rice', 'General Medicine', 'General Medicine')
    ]
    
    cursor.executemany("""
        INSERT INTO doctors (doctor_id, first_name, last_name, specialty, department) 
        VALUES (?, ?, ?, ?, ?)
    """, doctors_data)
    
    # Insert admissions
    admissions_data = [
        (1, '2023-01-10', '2023-01-15', 0, 5),
        (2, '2023-02-05', '2023-02-10', 1, 5),
        (3, '2023-02-20', '2023-02-28', 0, 8),
        (4, '2023-03-05', '2023-03-10', 1, 5),
        (5, '2023-03-15', '2023-03-20', 0, 5),
        (6, '2023-04-01', '2023-04-08', 0, 7),
        (7, '2023-04-12', '2023-04-17', 1, 5),
        (8, '2023-04-25', '2023-05-01', 0, 6),
        (9, '2023-05-10', '2023-05-16', 1, 6),
        (10, '2023-05-20', '2023-05-26', 0, 6),
        (11, '2023-06-01', '2023-06-06', 0, 5),
        (12, '2023-06-12', '2023-06-17', 1, 5),
        (13, '2023-06-22', '2023-06-27', 0, 5),
        (14, '2023-07-01', '2023-07-05', 1, 4),
        (15, '2023-07-10', '2023-07-15', 0, 5),
        (16, '2023-07-18', '2023-07-24', 1, 6),
        (17, '2023-08-01', '2023-08-06', 0, 5),
        (18, '2023-08-10', '2023-08-15', 1, 5),
        (19, '2023-08-18', '2023-08-23', 0, 5),
        (20, '2023-09-01', '2023-09-07', 1, 6)
    ]
    
    cursor.executemany("""
        INSERT INTO admissions (patient_id, admission_date, discharge_date, readmitted, length_of_stay) 
        VALUES (?, ?, ?, ?, ?)
    """, admissions_data)
    
    # Insert diagnoses
    diagnoses_data = [
        (1, 17, 'I21', 'Will seven medical.'),
        (2, 3, 'I10', 'That fear.'),
        (3, 4, 'E11', 'Participant check several much.'),
        (4, 6, 'C50', 'Truth out major born guy.'),
        (5, 14, 'F32', 'Dream drive note.'),
        (6, 3, 'I21', 'Beat magazine.'),
        (7, 13, 'F32', 'Within mouth.'),
        (8, 15, 'F32', 'Campaign little near.'),
        (9, 9, 'F32', 'Month parent who.'),
        (10, 1, 'C50', 'Sense ready require human public.'),
        (11, 4, 'C50', 'Just military building different.'),
        (12, 18, 'J45', 'Again network open according.'),
        (13, 11, 'I10', 'Arrive attack all form method.'),
        (14, 10, 'I21', 'Protect Democrat car.'),
        (15, 6, 'I21', 'Office drug list imagine behind.'),
        (16, 1, 'C50', 'Great in tell approach.'),
        (17, 9, 'F32', 'Art rock.'),
        (18, 6, 'F32', 'Eat couple.'),
        (19, 4, 'C50', 'Cell contain leg themselves.'),
        (20, 10, 'C50', 'Kitchen technology.')
    ]
    
    cursor.executemany("""
        INSERT INTO diagnoses (diagnosis_id, admission_id, diagnosis_code, description) 
        VALUES (?, ?, ?, ?)
    """, diagnoses_data)
    
    # Insert procedures
    procedures_data = [
        (1, 17, '70450', 'Better present music.'),
        (2, 7, '80050', 'Better.'),
        (3, 12, '80050', 'Coach magazine.'),
        (4, 18, '70450', 'Ten total.'),
        (5, 1, '70450', 'Her world.'),
        (6, 11, '92928', 'Unit size.'),
        (7, 1, '93010', 'Institution whatever.'),
        (8, 12, '93005', 'Product main couple.'),
        (9, 8, '93010', 'Why often.'),
        (10, 8, '70450', 'Article finish anyone.'),
        (11, 3, '93010', 'Me system church.'),
        (12, 16, '93010', 'Bag control organization.'),
        (13, 18, '80050', 'Identify walk.'),
        (14, 5, '12001', 'East organization people.'),
        (15, 16, '70450', 'Price north first.'),
        (16, 6, '93005', 'Daughter respond.'),
        (17, 17, '70450', 'Enter capital.'),
        (18, 14, '80050', 'Lead upon.'),
        (19, 18, '12001', 'Act perform.'),
        (20, 7, '12001', 'You available defense.')
    ]
    
    cursor.executemany("""
        INSERT INTO procedures (procedure_id, admission_id, procedure_code, description) 
        VALUES (?, ?, ?, ?)
    """, procedures_data)
    
    # Insert medications
    medications_data = [
        (1, 10, 'Aspirin', '348mg', 'As needed'),
        (2, 12, 'Aspirin', '465mg', 'As needed'),
        (3, 15, 'Lisinopril', '131mg', 'Once daily'),
        (4, 3, 'Albuterol', '15mg', 'As needed'),
        (5, 18, 'Metformin', '306mg', 'Once daily'),
        (6, 1, 'Lisinopril', '367mg', 'As needed'),
        (7, 2, 'Metformin', '39mg', 'Once daily'),
        (8, 11, 'Lisinopril', '268mg', 'Once daily'),
        (9, 9, 'Levothyroxine', '253mg', 'Once daily'),
        (10, 18, 'Metformin', '375mg', 'As needed'),
        (11, 19, 'Aspirin', '129mg', 'Twice daily'),
        (12, 14, 'Metformin', '53mg', 'Once daily'),
        (13, 14, 'Albuterol', '221mg', 'Twice daily'),
        (14, 15, 'Levothyroxine', '32mg', 'As needed'),
        (15, 4, 'Lisinopril', '211mg', 'As needed'),
        (16, 11, 'Lisinopril', '132mg', 'Once daily'),
        (17, 7, 'Atorvastatin', '234mg', 'Once daily'),
        (18, 14, 'Metformin', '147mg', 'Twice daily'),
        (19, 8, 'Lisinopril', '231mg', 'As needed'),
        (20, 4, 'Lisinopril', '338mg', 'As needed')
    ]
    
    cursor.executemany("""
        INSERT INTO medications (medication_id, admission_id, medication_name, dosage, frequency) 
        VALUES (?, ?, ?, ?, ?)
    """, medications_data)
    
    # Insert admission_doctors
    admission_doctors_data = [
        (1, 3, 'Primary'),
        (6, 14, 'Consulting'),
        (16, 7, 'Consulting'),
        (2, 6, 'Consulting'),
        (1, 13, 'Consulting'),
        (15, 10, 'Consulting'),
        (18, 16, 'Primary'),
        (7, 10, 'Primary'),
        (2, 19, 'Primary'),
        (11, 2, 'Primary'),
        (19, 16, 'Primary'),
        (2, 17, 'Primary'),
        (6, 3, 'Primary'),
        (8, 13, 'Primary'),
        (19, 8, 'Primary'),
        (20, 3, 'Consulting'),
        (19, 19, 'Consulting'),
        (9, 7, 'Consulting'),
        (8, 9, 'Consulting'),
        (5, 10, 'Consulting')
    ]
    
    cursor.executemany("""
        INSERT INTO admission_doctors (admission_id, doctor_id, role) 
        VALUES (?, ?, ?)
    """, admission_doctors_data)
    
    # Commit changes
    conn.commit()
    conn.close()
    
    print(f"✅ Database created successfully at {DB_PATH}")
    
    # Verify the database
    conn = sqlite3.connect(str(DB_PATH))
    cursor = conn.cursor()
    
    # Check tables
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = cursor.fetchall()
    print(f"📊 Tables created: {[table[0] for table in tables]}")
    
    # Check record counts
    for table in tables:
        table_name = table[0]
        cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
        count = cursor.fetchone()[0]
        print(f"   {table_name}: {count} records")
    
    conn.close()
    return True

if __name__ == "__main__":
    create_database()
