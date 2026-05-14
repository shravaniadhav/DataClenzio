import pandas as pd
import os
import numpy as np

HERE = os.path.dirname(__file__)
TRAIN_HEALTH = os.path.join(HERE, "..", "datasets", "healthcare", "training_healthcare.csv")

# ---------------------------
# Load training dataset
# ---------------------------
def load_training_data():
    try:
        df = pd.read_csv(TRAIN_HEALTH)
        df.columns = [c.strip() for c in df.columns]
        return df
    except Exception:
        return pd.DataFrame(columns=[
            'Diagnosis','Min_Age','Max_Age','Symptoms','Test_Name',
            'Min_Value','Max_Value','Medications'
        ])

TRAIN_DF = load_training_data()

# ---------------------------
# Predict diagnosis from symptoms & age
# ---------------------------
def predict_diagnosis_from_symptoms(symptoms_str, age):
    symptoms_str = str(symptoms_str).lower()
    age = float(age) if age not in [None, np.nan] else None
    best_diag = None
    best_score = 0.0

    for _, row in TRAIN_DF.iterrows():
        diag_symptoms = str(row.get('Symptoms', '')).lower().split('|')
        diag_symptoms = [s.strip() for s in diag_symptoms if s.strip()]
        if not diag_symptoms:
            continue

        # simple overlap count
        overlap = sum(1 for s in diag_symptoms if s in symptoms_str)
        score = overlap / len(diag_symptoms)

        # age check boosts confidence if within range
        min_age = row.get('Min_Age', 0)
        max_age = row.get('Max_Age', 100)
        if age is not None and min_age <= age <= max_age:
            score += 0.1

        if score > best_score:
            best_score = score
            best_diag = row['Diagnosis']

    return best_diag, round(min(best_score, 1.0), 2) if best_diag else (None, 0.0)

# ---------------------------
# Get min/max lab test info for a diagnosis
# ---------------------------
def get_training_test_info(diagnosis):
    diagnosis = str(diagnosis).strip().lower()
    df = TRAIN_DF[TRAIN_DF['Diagnosis'].str.strip().str.lower() == diagnosis]
    if df.empty:
        return None
    row = df.iloc[0]
    return {
        'Min_Age': row.get('Min_Age', np.nan),
        'Max_Age': row.get('Max_Age', np.nan),
        'Test_Name': row.get('Test_Name', None),
        'Min_Value': row.get('Min_Value', np.nan),
        'Max_Value': row.get('Max_Value', np.nan)
    }

# ---------------------------
# NEW FUNCTION: Correct/Fix Diagnosis & Medications
# ---------------------------
# ---------------------------
# NEW FUNCTION: Correct/Fix Diagnosis & Medications
# ---------------------------
def correct_diagnosis_and_medication(df_input):
    df = df_input.copy()
    df['Correction_Flag'] = ""

    for i, row in df.iterrows():
        symptoms = str(row.get('Symptoms', '')).strip()
        desc = str(row.get('Description', '')).strip()
        age = row.get('Age', np.nan)
        diag = str(row.get('Diagnosis', '')).strip()
        meds = str(row.get('Medications', '')).strip()

        # Prefer Symptoms → Description
        if symptoms == "" and desc != "":
            symptoms = desc

        # Predict using symptoms
        predicted_diag, score = predict_diagnosis_from_symptoms(symptoms, age)

        # If nothing found, skip
        if not predicted_diag:
            continue

        # --- Correct or fill Diagnosis ---
        if diag == "" or diag.lower() != predicted_diag.lower():
            df.at[i, 'Diagnosis'] = predicted_diag
            df.at[i, 'Correction_Flag'] += f"Diagnosis set to {predicted_diag}; "

        # --- Correct or fill Medications ---
        med_row = TRAIN_DF[TRAIN_DF['Diagnosis'].str.lower() == predicted_diag.lower()]
        if not med_row.empty:
            correct_meds = str(med_row.iloc[0].get('Medications', '')).strip()
            # Only replace if medications are missing or incorrect
            if meds == "" or meds.lower() not in correct_meds.lower():
                df.at[i, 'Medications'] = correct_meds
                df.at[i, 'Correction_Flag'] += "Medications corrected; "

    return df
