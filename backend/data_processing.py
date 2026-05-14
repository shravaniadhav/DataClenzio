import os
import re
import json
import pandas as pd
import numpy as np
from . import ml_data_processing as ml_dp

HERE = os.path.dirname(__file__)
TRAIN_EDU = os.path.join(HERE, "..", "datasets", "education", "training_subjects.csv")
TRAIN_HEALTH = os.path.join(HERE, "..", "datasets", "healthcare", "training_healthcare.csv")
RULES_FILE = os.path.join(HERE, "cleaning_profiles", "rules.json")

# ---------------------------
# Utility helpers
# ---------------------------
def _safe_str(x):
    return "" if pd.isna(x) else str(x).strip()

def _num_from_string(s):
    """Robust numeric extractor from strings like '120 mg/dL' or '95%'."""
    if s is None:
        return np.nan
    try:
        s = str(s)
        m = re.search(r"[-+]?\d*\.?\d+(?:e[-+]?\d+)?", s)
        return float(m.group()) if m else np.nan
    except Exception:
        return np.nan

def _parse_lab_value_with_unit(val):
    """Return (num, unit). Use ml_dp.parse_lab_value if available, else local parse."""
    try:
        if hasattr(ml_dp, "parse_lab_value"):
            out = ml_dp.parse_lab_value(val)
            if isinstance(out, tuple) and len(out) >= 2:
                return out[0], out[1] or ""
    except Exception:
        pass

    if val is None:
        return np.nan, ""
    s = str(val).strip()
    m = re.match(r'\s*([-+]?\d*\.?\d+(?:e[-+]?\d+)?)\s*(.*)$', s)
    if m:
        try:
            num = float(m.group(1))
            unit = m.group(2).strip()
            return num, unit
        except Exception:
            return np.nan, ""
    return np.nan, ""

# ---------------------------
# Basic cleaning helpers
# ---------------------------
def remove_duplicates(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    pk_cols = [c for c in df.columns if 'ID' in c.upper()]
    if pk_cols:
        return df.drop_duplicates(subset=pk_cols, keep='first')
    return df.drop_duplicates(keep='first')

def fill_missing(df: pd.DataFrame, domain: str = 'education') -> pd.DataFrame:
    """
    Fill categorical columns with mode/Unknown and numeric-like columns with median.
    This safely handles string columns containing numeric values.
    """
    df = df.copy()
    domain = domain.lower()

    # Keep original columns for reference
    cols = list(df.columns)

    # 1) Categorical (object) -> fill with mode or "Unknown"
    for col in df.select_dtypes(include=['object']).columns:
        try:
            if df[col].isnull().any() or (df[col] == "").any():
                mode = df[col].mode(dropna=True)
                fill_val = mode.iloc[0] if (not mode.empty and str(mode.iloc[0]).strip() != "") else "Unknown"
                df[col] = df[col].replace("", np.nan).fillna(fill_val)
        except Exception:
            df[col] = df[col].replace("", np.nan).fillna("Unknown")

    # 2) Numeric-like columns: detect numeric values even if dtype==object
    for col in cols:
        try:
            # try convert column to numeric (coerce invalid -> NaN)
            converted = pd.to_numeric(df[col], errors='coerce')
            # if at least one numeric value exists, treat column as numeric
            if converted.notna().sum() > 0:
                med = converted.median()
                df[col] = converted.fillna(med)
        except Exception:
            # leave as-is
            continue

    # 3) Attendance cleanup (strip %)
    for col in df.columns:
        if 'attendance' in col.lower():
            try:
                df[col] = df[col].astype(str).str.replace('%', '', regex=False)
                df[col] = pd.to_numeric(df[col], errors='coerce').fillna(df[col].median())
            except Exception:
                pass

    # 4) Education domain: sensible default Stream for Class < 11
    if domain == 'education' and 'Class' in df.columns:
        try:
            # attempt to parse training to know streams
            edu_train = pd.read_csv(TRAIN_EDU, dtype=str).fillna("")
            edu_train['Class'] = edu_train['Class'].astype(str).str.strip()
            edu_train['Stream'] = edu_train['Stream'].astype(str).str.strip()
        except Exception:
            edu_train = None

        for idx, row in df.iterrows():
            stream_val = _safe_str(row.get('Stream', ''))
            class_val = _safe_str(row.get('Class', ''))
            try:
                class_num = int(class_val) if class_val != "" else None
            except Exception:
                class_num = None
            if (stream_val == "" or stream_val.lower() == "unknown") and class_num is not None:
                if class_num < 11:
                    df.at[idx, 'Stream'] = "General"
                else:
                    # keep as provided or empty
                    pass
    return df

def detect_outliers_and_clip(df: pd.DataFrame, domain: str = 'education') -> pd.DataFrame:
    df = df.copy()
    domain = domain.lower()

    # Standard subject candidates
    subject_candidates = [
        'Math','English','Science','Art','Physics','Chemistry','Biology','Social',
        'Accounts','Economics','Business Studies','History','Political Science',
        'Geography','Sociology','Computer'
    ]

    if domain == 'education':
        for c in subject_candidates:
            if c in df.columns:
                try:
                    df[c] = pd.to_numeric(df[c], errors='coerce').clip(0,100)
                    df[c] = df[c].fillna(df[c].median())
                except Exception:
                    # fallback: attempt to coerce and replace with zeros
                    try:
                        df[c] = pd.to_numeric(df[c], errors='coerce').fillna(0)
                    except Exception:
                        pass

    # IQR clipping for other numeric columns
    numeric_cols = [c for c in df.select_dtypes(include=[np.number]).columns]
    for c in numeric_cols:
        try:
            Q1 = df[c].quantile(0.25)
            Q3 = df[c].quantile(0.75)
            IQR = Q3 - Q1
            if pd.isna(IQR) or IQR == 0:
                continue
            low, high = Q1 - 1.5 * IQR, Q3 + 1.5 * IQR
            mask = (df[c] < low) | (df[c] > high)
            if mask.any():
                df.loc[mask, c] = df[c].median()
        except Exception:
            continue

    return df

# ---------------------------
# Education helpers
# ---------------------------
def load_subject_training() -> pd.DataFrame:
    try:
        edu_train = pd.read_csv(TRAIN_EDU, dtype=str).fillna("")
        edu_train['Class'] = edu_train['Class'].astype(str).str.strip()
        edu_train['Stream'] = edu_train['Stream'].astype(str).str.strip()
        return edu_train
    except Exception:
        return pd.DataFrame(columns=['Class','Stream','Subjects_Allowed'])

def _allowed_subjects_for(cls: str, stream: str, edu_train: pd.DataFrame):
    cls = str(cls).strip()
    stream = str(stream).strip()
    if edu_train is None or edu_train.empty:
        return []
    sel = edu_train[(edu_train['Class'] == cls) & (edu_train['Stream'] == stream)]
    if sel.empty:
        sel = edu_train[(edu_train['Class'] == cls)]
    if sel.empty:
        return []
    s = str(sel.iloc[0].get('Subjects_Allowed',''))
    return [x.strip() for x in s.split('|') if x.strip()]

def validate_and_correct_subjects_and_columns(df: pd.DataFrame):
    """
    - Rebuild Subjects per row using training (Class+Stream) and marks present.
    - Drop subject-columns that are not required for any row.
    - Add needed subject-columns (as NaN) if missing.
    - Return (df_modified, flagged_rows_df)
    """
    df = df.copy()
    edu_train = load_subject_training()

    if 'Subjects' not in df.columns:
        df['Subjects'] = ""

    # Keep original provided subjects for comparison
    original_subjects = {}
    if 'Subjects' in df.columns:
        for idx, val in df['Subjects'].items():
            original_subjects[idx] = [s.strip() for s in _safe_str(val).split('|') if s.strip()]

    rows_subjects = {}  # idx -> reconstructed subjects list
    subjects_needed_global = set()

    # Collect all possible subjects from training for pruning
    all_subject_candidates = set()
    if edu_train is not None and not edu_train.empty:
        for _, r in edu_train.iterrows():
            for sub in str(r.get('Subjects_Allowed','')).split('|'):
                subn = sub.strip()
                if subn:
                    all_subject_candidates.add(subn)

    # For each row, compute allowed subjects and which of those have marks present
    for idx, row in df.iterrows():
        cls = _safe_str(row.get('Class',''))
        stream = _safe_str(row.get('Stream',''))
        allowed = _allowed_subjects_for(cls, stream, edu_train)
        # choose allowed subjects that exist as columns and have non-null value for this row
        subjects_with_marks = [s for s in allowed if s in df.columns and pd.notna(row.get(s, np.nan))]
        # If none found, pick first up-to-3 allowed (fallback)
        if not subjects_with_marks:
            subjects_with_marks = allowed[:min(3, len(allowed))]
        # Deduplicate preserve order
        seen = set()
        subjects_with_marks = [x for x in subjects_with_marks if not (x in seen or seen.add(x))]
        rows_subjects[idx] = subjects_with_marks
        subjects_needed_global.update(subjects_with_marks)
        # set Subjects column to reconstructed value
        df.at[idx, 'Subjects'] = "|".join(subjects_with_marks)

    # Prune subject columns that aren't required by any row
    subject_columns_in_df = [c for c in df.columns if c in all_subject_candidates]
    cols_to_drop = [c for c in subject_columns_in_df if c not in subjects_needed_global]
    if cols_to_drop:
        df.drop(columns=cols_to_drop, inplace=True)

    # Add missing needed subject columns as NaN
    for sub in subjects_needed_global:
        if sub not in df.columns:
            df[sub] = np.nan

    # Reorder: make 'Subjects' appear after 'Stream' if possible
    try:
        cols = list(df.columns)
        if 'Stream' in cols and 'Subjects' in cols:
            cols.remove('Subjects')
            insert_pos = cols.index('Stream') + 1
            cols.insert(insert_pos, 'Subjects')
            df = df[cols]
    except Exception:
        pass

    # Build flagged rows where provided subjects differ from reconstructed
    flagged = []
    for idx, row in df.iterrows():
        provided = original_subjects.get(idx, [])
        expected = rows_subjects.get(idx, [])
        if set(provided) != set(expected):
            flagged.append({
                **row.to_dict(),
                'Flag_Wrong': True,
                'Issue': f"Subjects reconstructed for Class='{row.get('Class','')}', Stream='{row.get('Stream','')}'",
                'Suggested_Correction': "|".join(expected)
            })

    flagged_df = pd.DataFrame(flagged) if flagged else pd.DataFrame(columns=df.columns.tolist() + ['Flag_Wrong','Issue','Suggested_Correction'])
    return df, flagged_df

def calculate_grade_from_marks_row(row):
    """
    Grade rules:
      - Use average of all valid subject marks if present.
      - If no subject columns but 'Marks' present -> use Marks.
      - If any core subject present (Math/English/Science) and <35 -> F.
      - Buckets: A >=85, B >=70, C >=50, D >=35, F otherwise.
    """
    # Define subject set consistent with training subjects
    subject_list = [
        'Math','English','Science','Art','Physics','Chemistry','Biology','Social',
        'Accounts','Economics','Business Studies','History','Political Science','Geography','Sociology','Computer'
    ]
    # find subject columns in row with numeric values
    subject_vals = []
    for s in subject_list:
        if s in row.index and pd.notna(row[s]):
            try:
                subject_vals.append(float(row[s]))
            except Exception:
                continue

    # If subject marks available, use them
    if subject_vals:
        core_vals = []
        for core in ['Math','English','Science']:
            if core in row.index and pd.notna(row[core]):
                try:
                    core_vals.append(float(row[core]))
                except Exception:
                    pass
        # core fail
        if core_vals and any(v < 35 for v in core_vals):
            return "F"
        avg = sum(subject_vals) / len(subject_vals)
        if avg >= 85:
            return "A"
        if avg >= 70:
            return "B"
        if avg >= 50:
            return "C"
        if avg >= 35:
            return "D"
        return "F"

    # fallback: single Marks column if present
    if 'Marks' in row.index and pd.notna(row['Marks']):
        try:
            marks_val = float(row['Marks'])
            if marks_val >= 85:
                return "A"
            if marks_val >= 70:
                return "B"
            if marks_val >= 50:
                return "C"
            if marks_val >= 35:
                return "D"
            return "F"
        except Exception:
            return "N/A"

    return "N/A"

def validate_and_correct_grades(df: pd.DataFrame):
    df = df.copy()
    flagged = []

    # find grade column or create one
    grade_cols = [c for c in df.columns if 'grade' in c.lower()]
    if not grade_cols:
        df['Grade'] = ""
        grade_cols = ['Grade']

    for idx, row in df.iterrows():
        expected = calculate_grade_from_marks_row(row)
        for gcol in grade_cols:
            existing = _safe_str(row.get(gcol, ""))
            # treat empty / n/a / unknown as missing
            if existing == "" or existing.upper() in ['N/A','UNKNOWN']:
                df.at[idx, gcol] = expected
                if existing.upper() != expected:
                    flagged.append({**row.to_dict(), 'Flag_Wrong': True, 'Issue': f"{gcol} missing/filled", 'Suggested_Correction': expected})
            else:
                if existing != expected:
                    df.at[idx, gcol] = expected
                    flagged.append({**row.to_dict(), 'Flag_Wrong': True, 'Issue': f"{gcol} mismatch (was {existing})", 'Suggested_Correction': expected})

    flagged_df = pd.DataFrame(flagged) if flagged else pd.DataFrame(columns=df.columns.tolist() + ['Flag_Wrong','Issue','Suggested_Correction'])
    return df, flagged_df

# ---------------------------
# Healthcare helpers
# ---------------------------
def validate_and_correct_healthcare(df: pd.DataFrame):
    df = df.copy()
    flagged = []

    if 'Symptoms' not in df.columns:
        df['Symptoms'] = ""

    for idx, row in df.iterrows():
        diag = _safe_str(row.get('Diagnosis', ''))
        age = row.get('Age', np.nan)
        symptoms = _safe_str(row.get('Symptoms', ''))

        # Predict diagnosis
        try:
            pred_diag, conf = ml_dp.predict_diagnosis_from_symptoms(symptoms, age)
        except Exception:
            pred_diag, conf = None, 0.0

        if pred_diag and diag and pred_diag.lower() != diag.lower() and conf >= 0.45:
            old_diag = diag
            df.at[idx, 'Diagnosis'] = pred_diag
            flagged.append({**row.to_dict(), 'Flag_Wrong': True, 'Issue': f"Diagnosis corrected from '{old_diag}' -> '{pred_diag}' (conf={conf:.2f})", 'Suggested_Correction': pred_diag})
            diag = pred_diag

        # Age & lab checks using training info
        info = None
        try:
            info = ml_dp.get_training_test_info(diag)
        except Exception:
            info = None

        if info:
            # Age validation
            try:
                min_a = float(info.get('Min_Age', np.nan))
                max_a = float(info.get('Max_Age', np.nan))
            except Exception:
                min_a, max_a = np.nan, np.nan

            if pd.notna(age) and pd.notna(min_a) and pd.notna(max_a):
                try:
                    agef = float(age)
                    if agef < min_a or agef > max_a:
                        corrected_age = int((min_a + max_a) // 2)
                        df.at[idx, 'Age'] = corrected_age
                        flagged.append({**row.to_dict(), 'Flag_Wrong': True, 'Issue': f"Age out of expected range for {diag} ({min_a}-{max_a})", 'Suggested_Correction': corrected_age})
                except Exception:
                    pass

            # Lab test validation & imputation
            test_col = info.get('Test_Name') if info.get('Test_Name') else 'Lab_Result'
            if test_col not in df.columns and 'Lab_Result' in df.columns:
                test_col = 'Lab_Result'

            val_raw = row.get(test_col, np.nan)
            num, unit = _parse_lab_value_with_unit(val_raw)
            minv = info.get('Min_Value', np.nan)
            maxv = info.get('Max_Value', np.nan)

            try:
                minvf = float(minv) if not pd.isna(minv) else np.nan
                maxvf = float(maxv) if not pd.isna(maxv) else np.nan
            except Exception:
                minvf, maxvf = np.nan, np.nan

            # If numeric present, compare & correct if out-of-range
            if not pd.isna(num) and not pd.isna(minvf) and not pd.isna(maxvf):
                try:
                    numf = float(num)
                    if numf < minvf or numf > maxvf:
                        corrected_num = round((minvf + maxvf) / 2.0, 2)
                        corrected_str = f"{corrected_num} {unit}".strip()
                        df.at[idx, test_col] = corrected_str
                        flagged.append({**row.to_dict(), 'Flag_Wrong': True, 'Issue': f"{test_col} ({num}) out of range ({minv}-{maxv})", 'Suggested_Correction': corrected_str})
                except Exception:
                    pass
            else:
                # missing numeric but we have a valid range -> impute midpoint
                if pd.isna(num) and not pd.isna(minvf) and not pd.isna(maxvf):
                    try:
                        corrected_num = round((minvf + maxvf) / 2.0, 2)
                        corrected_str = f"{corrected_num} {unit}".strip()
                        df.at[idx, test_col] = corrected_str
                        flagged.append({**row.to_dict(), 'Flag_Wrong': True, 'Issue': f"{test_col} missing -> imputed", 'Suggested_Correction': corrected_str})
                    except Exception:
                        pass
        else:
            if diag:
                df.at[idx, 'Diagnosis'] = "General Checkup"
                flagged.append({**row.to_dict(), 'Flag_Wrong': True, 'Issue': f"Unrecognized diagnosis '{diag}' (no training match)", 'Suggested_Correction': "General Checkup"})

    flagged_df = pd.DataFrame(flagged) if flagged else pd.DataFrame(columns=list(df.columns) + ['Flag_Wrong','Issue','Suggested_Correction'])
    return df, flagged_df

# ---------------------------
# Top-level pipeline
# ---------------------------
def get_cleaned_dataset(df: pd.DataFrame, domain: str = 'education'):
    domain = domain.lower()
    df_work = df.copy()
    df_work.columns = [c.strip() for c in df_work.columns]

    # 1. Remove duplicates
    df_work = remove_duplicates(df_work)

    # 2. Fill missing (safe numeric handling)
    df_work = fill_missing(df_work, domain)

    # 3. Outlier detection & clip
    df_work = detect_outliers_and_clip(df_work, domain)

    # 4. Domain-specific cleaning
    flagged_parts = []
    if domain == 'education':
        df_work, f_subj = validate_and_correct_subjects_and_columns(df_work)
        if not f_subj.empty:
            flagged_parts.append(f_subj)
        df_work, f_grade = validate_and_correct_grades(df_work)
        if not f_grade.empty:
            flagged_parts.append(f_grade)
    elif domain == 'healthcare':
        df_work, f_health = validate_and_correct_healthcare(df_work)
        if not f_health.empty:
            flagged_parts.append(f_health)

    # Combine flagged parts
    if flagged_parts:
        df_flagged = pd.concat(flagged_parts, ignore_index=True, sort=False)
        for hc in ['Flag_Wrong','Issue','Suggested_Correction']:
            if hc not in df_flagged.columns:
                df_flagged[hc] = np.nan
    else:
        df_flagged = pd.DataFrame(columns=list(df_work.columns) + ['Flag_Wrong','Issue','Suggested_Correction'])

    return df_work, df_flagged

# ---------------------------
# Rules handling
# ---------------------------
def load_rules():
    try:
        if os.path.exists(RULES_FILE):
            with open(RULES_FILE, 'r') as f:
                return json.load(f)
    except Exception:
        pass
    return {}

def save_rules(flagged_df: pd.DataFrame):
    if flagged_df is None or flagged_df.empty:
        return
    rules = load_rules()
    existing = rules.get("rules", []) if isinstance(rules, dict) else []
    for _, row in flagged_df.iterrows():
        issue = _safe_str(row.get('Issue',''))
        suggestion = _safe_str(row.get('Suggested_Correction',''))
        if issue and suggestion:
            entry = {"issue": issue, "suggestion": suggestion}
            if entry not in existing:
                existing.append(entry)
    final = {"rules": existing}
    os.makedirs(os.path.dirname(RULES_FILE), exist_ok=True)
    with open(RULES_FILE, 'w') as f:
        json.dump(final, f, indent=2)
