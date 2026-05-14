# import streamlit as st
# import pandas as pd
# from io import BytesIO
# from backend import data_processing as dp
# import plotly.express as px
# from PIL import Image
# import os

# HERE = os.path.dirname(__file__)

# logo_path = os.path.join(HERE, "..", "logo.png")

# logo = Image.open(logo_path)

# st.set_page_config(
#     page_title="DataClenzio",
#     page_icon=logo,
#     layout="wide"
# )
# # ---------------------------
# # CSS Styling
# # ---------------------------
# st.markdown("""
# <style>
# /* Background */
# .main {
#     background-color: #f7f9fb;
# }

# /* Block container */
# .block-container {
#     padding-top: 2rem;
#     padding-bottom: 2rem;
# }

# /* General fonts */
# h1, h3, p, li, span {
#     font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
# }

# /* Main Title */
# h1 {
#     color: #12355b;
#     letter-spacing: 0.5px;
# }

# /* Section headers styled as cards */
# .section-title {
#     background: linear-gradient(135deg, #e9eff7 0%, #ffffff 100%);
#     color: #1f4e79;
#     font-weight: 700;
#     font-size: 22px;
#     padding: 0.7rem 1rem;
#     border-left: 6px solid #1f4e79;
#     border-radius: 6px;
#     margin-top: 2rem;
#     margin-bottom: 1rem;
#     box-shadow: 0 1px 3px rgba(0,0,0,0.08);
# }

# /* Buttons */
# div.stButton > button {
#     background-color: #1f4e79;
#     color: white;
#     border: none;
#     border-radius: 6px;
#     padding: 0.6rem 1.2rem;
#     font-weight: 600;
#     font-size: 16px;
#     transition: 0.3s;
# }
# div.stButton > button:hover {
#     background-color: #2f70b5;
# }

# /* File uploader */
# [data-testid="stFileUploader"] section {
#     background-color: white;
#     border: 1px solid #d0d7de;
#     border-radius: 10px;
#     padding: 1rem;
#     box-shadow: 0px 1px 3px rgba(0,0,0,0.1);
# }

# /* Select box */
# div[data-baseweb="select"] {
#     border-radius: 8px !important;
# }

# /* Dataframe containers */
# div[data-testid="stDataFrame"] {
#     background-color: #ffffff;
#     border-radius: 8px;
#     padding: 0.5rem;
#     box-shadow: 0 1px 3px rgba(0,0,0,0.05);
#     margin-bottom: 1rem;
# }

# /* Horizontal divider */
# hr {
#     border: 0;
#     height: 1px;
#     background: #d9e3f0;
#     margin: 1.5rem 0;
# }
# </style>
# """, unsafe_allow_html=True)

# # ---------------------------
# # App Title
# # ---------------------------
# st.markdown("""
# <h1 style="text-align:center; font-size:42px; font-weight:700;">
# DataClenzio
# </h1>
# <p style="
#     text-align:center; 
#     color:#555; 
#     font-size:17px;
#     margin-top:-10px;
# ">
# Clean, Validate & Correct Datasets for Education and Healthcare .
# </p>
# <hr>
# """, unsafe_allow_html=True)

# # ---------------------------
# # Upload Section
# # ---------------------------
# st.markdown('<div class="section-title">Upload Dataset</div>', unsafe_allow_html=True)
# uploaded_file = st.file_uploader("Upload CSV / Excel / JSON", type=['csv','xlsx','json'])
# domain = st.selectbox("Select Domain", ['education', 'healthcare'])

# if uploaded_file:
#     try:
#         if uploaded_file.name.endswith('.csv'):
#             df = pd.read_csv(uploaded_file, on_bad_lines='skip')
#         elif uploaded_file.name.endswith('.xlsx'):
#             df = pd.read_excel(uploaded_file)
#         elif uploaded_file.name.endswith('.json'):
#             df = pd.read_json(uploaded_file)
#         else:
#             st.error("Unsupported file format!")
#             st.stop()
#     except Exception as e:
#         st.error(f"Failed to read file: {e}")
#         st.stop()

#     # ---------------------------
#     # Dataset Preview
#     # ---------------------------
#     st.markdown('<div class="section-title">Dataset Preview</div>', unsafe_allow_html=True)
#     st.dataframe(df, use_container_width=True)

#     # ---------------------------
#     # Duplicate Detection
#     # ---------------------------
#     st.markdown('<div class="section-title">Duplicate Records</div>', unsafe_allow_html=True)
#     pk_cols = [c for c in df.columns if 'ID' in c.upper()]
#     duplicates_df = df[df.duplicated(subset=pk_cols if pk_cols else df.columns, keep=False)]
#     if not duplicates_df.empty:
#         st.warning(f"{len(duplicates_df)} duplicate rows detected.")
#         st.dataframe(duplicates_df.style.apply(lambda x: ['background-color: #FFBABA']*len(x), axis=1))
#     else:
#         st.success("No duplicates detected.")

#     # ---------------------------
#     # Cleaning Process
#     # ---------------------------
#     #st.markdown('<div class="section-title">Cleaning Process</div>', unsafe_allow_html=True)
#     with st.spinner("Cleaning dataset using AI models..."):
#         df_cleaned, df_flagged = dp.get_cleaned_dataset(df, domain)

#     # ---------------------------
#     # Flagged Rows
#     # ---------------------------
#     st.markdown('<div class="section-title">Flagged / Incorrect Entries</div>', unsafe_allow_html=True)
#     flagged_rows = df_flagged[df_flagged['Flag_Wrong']==True] if not df_flagged.empty else df_flagged
#     if not flagged_rows.empty:
#         display_cols = [c for c in flagged_rows.columns if c not in ['Flag_Wrong','Issue','Suggested_Correction']]
#         st.dataframe(flagged_rows[display_cols].style.apply(lambda x: ['background-color: #FFF3CD']*len(x), axis=1))
#         st.warning(f"{len(flagged_rows)} rows flagged for review.")
#     else:
#         st.success("No anomalies detected.")

#     # ---------------------------
#     # Charts Section
#     # ---------------------------
#     st.markdown('<div class="section-title">Summary Metrics & Charts</div>', unsafe_allow_html=True)
#     missing_count = df.isnull().sum()

#     fig1 = px.bar(
#         x=missing_count.index, y=missing_count.values,
#         labels={'x':'Columns','y':'Missing Count'},
#         title='Missing Values per Column',
#         color=missing_count.values,
#         color_continuous_scale='Blues'
#     )
#     fig1.update_traces(marker_line_color='rgb(8,48,107)', marker_line_width=1.5)
#     fig1.update_layout(title_font=dict(size=20), plot_bgcolor='rgba(240,240,240,0.9)')
#     st.plotly_chart(fig1, use_container_width=True)

#     fig2 = px.bar(
#         x=['Duplicates','Cleaned Rows'],
#         y=[len(duplicates_df), len(df_cleaned)],
#         title='Duplicates vs Cleaned Rows',
#         color=[len(duplicates_df), len(df_cleaned)],
#         color_continuous_scale='Blues'
#     )
#     st.plotly_chart(fig2, use_container_width=True)

#     fig3 = px.bar(
#         x=['Flagged','Cleaned'],
#         y=[len(flagged_rows), len(df_cleaned)],
#         title='Flagged Rows vs Cleaned',
#         color=[len(flagged_rows), len(df_cleaned)],
#         color_continuous_scale='Blues'
#     )
#     st.plotly_chart(fig3, use_container_width=True)

#     # ---------------------------
#     # Save Approved Fixes
#     # ---------------------------
#     st.markdown('<div class="section-title">Evolving Rules</div>', unsafe_allow_html=True)
#     if st.button("Save Approved Fixes as Rules"):
#         dp.save_rules(flagged_rows)
#         st.success("Rules saved successfully!")

#     # ---------------------------
#     # Download Section
#     # ---------------------------
#     st.markdown('<div class="section-title">Download Fully Cleaned Dataset</div>', unsafe_allow_html=True)
#     towrite = BytesIO()
#     df_cleaned.to_csv(towrite, index=False)
#     towrite.seek(0)
#     st.download_button(
#         label="Download Cleaned CSV",
#         data=towrite,
#         file_name="cleaned_dataset.csv",
#         mime="text/csv"
#     )




import streamlit as st
import pandas as pd
from io import BytesIO
from backend import data_processing as dp
import plotly.express as px
from PIL import Image
import os

# ---------------------------
# Paths
# ---------------------------
HERE = os.path.dirname(__file__)
BASE_DIR = os.path.dirname(HERE)

logo_path = os.path.join(BASE_DIR, "logo.png")
logo = Image.open(logo_path)

# ---------------------------
# Page Config
# ---------------------------
st.set_page_config(
    page_title="DataClenzio",
    page_icon=logo,
    layout="wide"
)

# ---------------------------
# CSS Styling
# ---------------------------
st.markdown("""
<style>

/* Background */
.main {
    background-color: #f7f9fb;
}

/* Block container */
.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}

/* General fonts */
h1, h3, p, li, span {
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
}

/* Main Title */
h1 {
    color: #12355b;
    letter-spacing: 0.5px;
}

/* Section headers */
.section-title {
    background: linear-gradient(135deg, #e9eff7 0%, #ffffff 100%);
    color: #1f4e79;
    font-weight: 700;
    font-size: 22px;
    padding: 0.7rem 1rem;
    border-left: 6px solid #1f4e79;
    border-radius: 6px;
    margin-top: 2rem;
    margin-bottom: 1rem;
    box-shadow: 0 1px 3px rgba(0,0,0,0.08);
}

/* Buttons */
div.stButton > button {
    background-color: #1f4e79;
    color: white;
    border: none;
    border-radius: 6px;
    padding: 0.6rem 1.2rem;
    font-weight: 600;
    font-size: 16px;
    transition: 0.3s;
}

div.stButton > button:hover {
    background-color: #2f70b5;
}

/* File uploader */
[data-testid="stFileUploader"] section {
    background-color: white;
    border: 1px solid #d0d7de;
    border-radius: 10px;
    padding: 1rem;
    box-shadow: 0px 1px 3px rgba(0,0,0,0.1);
}

/* Select box */
div[data-baseweb="select"] {
    border-radius: 8px !important;
}

/* Dataframe */
div[data-testid="stDataFrame"] {
    background-color: #ffffff;
    border-radius: 8px;
    padding: 0.5rem;
    box-shadow: 0 1px 3px rgba(0,0,0,0.05);
    margin-bottom: 1rem;
}

/* Divider */
hr {
    border: 0;
    height: 1px;
    background: #d9e3f0;
    margin: 1.5rem 0;
}

</style>
""", unsafe_allow_html=True)

# ---------------------------
# App Title
# ---------------------------
st.markdown("""
<h1 style="text-align:center; font-size:42px; font-weight:700;">
DataClenzio
</h1>

<p style="
    text-align:center;
    color:#555;
    font-size:17px;
    margin-top:-10px;
">
Clean, Validate & Correct Datasets for Education and Healthcare.
</p>

<hr>
""", unsafe_allow_html=True)

# ---------------------------
# Upload Section
# ---------------------------
st.markdown(
    '<div class="section-title">Upload Dataset</div>',
    unsafe_allow_html=True
)

# ---------------------------
# Sample Dataset Downloads
# ---------------------------
st.markdown("### Try Sample Datasets")

sample_dir = os.path.join(BASE_DIR, "sample_datasets")

sample_files = {
    "Education Sample 1": os.path.join(sample_dir, "education_sample1.csv"),
    "Education Sample 2": os.path.join(sample_dir, "education_sample2.csv"),
    "Healthcare Sample 1": os.path.join(sample_dir, "healthcare_sample1.csv"),
    "Healthcare Sample 2": os.path.join(sample_dir, "healthcare_sample2.csv"),
}

sample_option = st.selectbox(
    "Choose Sample Dataset",
    [
        "None",
        "Education Sample 1",
        "Education Sample 2",
        "Healthcare Sample 1",
        "Healthcare Sample 2"
    ],
    key="sample_select"
)

if sample_option != "None":

    sample_path = sample_files[sample_option]

    if os.path.exists(sample_path):

        with open(sample_path, "rb") as f:

            st.download_button(
                label=f"Download {sample_option}",
                data=f,
                file_name=os.path.basename(sample_path),
                mime="text/csv",
                key="sample_download"
            )

    else:
        st.error(f"Sample file not found: {sample_path}")

st.markdown("---")

# ---------------------------
# File Upload
# ---------------------------
uploaded_file = st.file_uploader(
    "Upload CSV / Excel / JSON",
    type=['csv', 'xlsx', 'json'],
    key="main_file_uploader"
)

# ---------------------------
# Domain Selection
# ---------------------------
domain = st.selectbox(
    "Select Domain",
    ['education', 'healthcare'],
    key="domain_selector"
)

# ---------------------------
# Process Uploaded File
# ---------------------------
if uploaded_file:

    try:

        if uploaded_file.name.endswith('.csv'):
            df = pd.read_csv(uploaded_file, on_bad_lines='skip')

        elif uploaded_file.name.endswith('.xlsx'):
            df = pd.read_excel(uploaded_file)

        elif uploaded_file.name.endswith('.json'):
            df = pd.read_json(uploaded_file)

        else:
            st.error("Unsupported file format!")
            st.stop()

    except Exception as e:
        st.error(f"Failed to read file: {e}")
        st.stop()

    # ---------------------------
    # Dataset Preview
    # ---------------------------
    st.markdown(
        '<div class="section-title">Dataset Preview</div>',
        unsafe_allow_html=True
    )

    st.dataframe(df, use_container_width=True)

    # ---------------------------
    # Duplicate Detection
    # ---------------------------
    st.markdown(
        '<div class="section-title">Duplicate Records</div>',
        unsafe_allow_html=True
    )

    pk_cols = [c for c in df.columns if 'ID' in c.upper()]

    duplicates_df = df[
        df.duplicated(
            subset=pk_cols if pk_cols else df.columns,
            keep=False
        )
    ]

    if not duplicates_df.empty:

        st.warning(f"{len(duplicates_df)} duplicate rows detected.")

        st.dataframe(
            duplicates_df.style.apply(
                lambda x: ['background-color: #FFBABA'] * len(x),
                axis=1
            )
        )

    else:
        st.success("No duplicates detected.")

    # ---------------------------
    # Cleaning Process
    # ---------------------------
    with st.spinner("Cleaning dataset using AI models..."):

        df_cleaned, df_flagged = dp.get_cleaned_dataset(
            df,
            domain
        )

    # ---------------------------
    # Flagged Rows
    # ---------------------------
    st.markdown(
        '<div class="section-title">Flagged / Incorrect Entries</div>',
        unsafe_allow_html=True
    )

    flagged_rows = (
        df_flagged[df_flagged['Flag_Wrong'] == True]
        if not df_flagged.empty
        else df_flagged
    )

    if not flagged_rows.empty:

        display_cols = [
            c for c in flagged_rows.columns
            if c not in [
                'Flag_Wrong',
                'Issue',
                'Suggested_Correction'
            ]
        ]

        st.dataframe(
            flagged_rows[display_cols].style.apply(
                lambda x: ['background-color: #FFF3CD'] * len(x),
                axis=1
            )
        )

        st.warning(
            f"{len(flagged_rows)} rows flagged for review."
        )

    else:
        st.success("No anomalies detected.")

    # ---------------------------
    # Charts Section
    # ---------------------------
    st.markdown(
        '<div class="section-title">Summary Metrics & Charts</div>',
        unsafe_allow_html=True
    )

    missing_count = df.isnull().sum()

    # Missing Values Chart
    fig1 = px.bar(
        x=missing_count.index,
        y=missing_count.values,
        labels={
            'x': 'Columns',
            'y': 'Missing Count'
        },
        title='Missing Values per Column',
        color=missing_count.values,
        color_continuous_scale='Blues'
    )

    fig1.update_traces(
        marker_line_color='rgb(8,48,107)',
        marker_line_width=1.5
    )

    fig1.update_layout(
        title_font=dict(size=20),
        plot_bgcolor='rgba(240,240,240,0.9)'
    )

    st.plotly_chart(fig1, use_container_width=True)

    # Duplicates vs Cleaned
    fig2 = px.bar(
        x=['Duplicates', 'Cleaned Rows'],
        y=[len(duplicates_df), len(df_cleaned)],
        title='Duplicates vs Cleaned Rows',
        color=[len(duplicates_df), len(df_cleaned)],
        color_continuous_scale='Blues'
    )

    st.plotly_chart(fig2, use_container_width=True)

    # Flagged vs Cleaned
    fig3 = px.bar(
        x=['Flagged', 'Cleaned'],
        y=[len(flagged_rows), len(df_cleaned)],
        title='Flagged Rows vs Cleaned',
        color=[len(flagged_rows), len(df_cleaned)],
        color_continuous_scale='Blues'
    )

    st.plotly_chart(fig3, use_container_width=True)

    # ---------------------------
    # Save Rules
    # ---------------------------
    st.markdown(
        '<div class="section-title">Evolving Rules</div>',
        unsafe_allow_html=True
    )

    if st.button("Save Approved Fixes as Rules"):

        dp.save_rules(flagged_rows)

        st.success("Rules saved successfully!")

    # ---------------------------
    # Download Cleaned Dataset
    # ---------------------------
    st.markdown(
        '<div class="section-title">Download Fully Cleaned Dataset</div>',
        unsafe_allow_html=True
    )

    towrite = BytesIO()

    df_cleaned.to_csv(towrite, index=False)

    towrite.seek(0)

    st.download_button(
        label="Download Cleaned CSV",
        data=towrite,
        file_name="cleaned_dataset.csv",
        mime="text/csv"
    )