import pandas as pd
from config.connect_sqlite import execute_sqlite_query

def extract_features():
    query = """
    SELECT 
        a.admission_id,
        p.gender,
        CAST((julianday('now') - julianday(p.date_of_birth)) / 365.25 AS INTEGER) AS age,
        a.length_of_stay,
        a.readmitted,
        d.specialty,
        dg.diagnosis_code
    FROM admissions a
    JOIN patients p ON a.patient_id = p.patient_id
    LEFT JOIN diagnoses dg ON a.admission_id = dg.admission_id
    LEFT JOIN admission_doctors ad ON a.admission_id = ad.admission_id
    LEFT JOIN doctors d ON ad.doctor_id = d.doctor_id;
    """

    df = execute_sqlite_query(query)

    # Group by admission_id to count diagnoses
    diag_count = df.groupby('admission_id')['diagnosis_code'].nunique().reset_index()
    diag_count.columns = ['admission_id','number_of_diagnosis']

    # Merge back
    df  = df.drop(columns=['diagnosis_code'])
    df = df.drop_duplicates()
    df = df.merge(diag_count,on='admission_id',how='left')
    
    # One-hot encode gender and specialty
    df = pd.get_dummies(df,columns=['gender','specialty'],drop_first=True)

    return df

if __name__ == "__main__":
    df = extract_features()
    print(df.head())
    df.to_csv("features.csv", index=False)
    print("Feature dataset saved to features")