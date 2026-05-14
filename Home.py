import streamlit as st
import base64

st.set_page_config(
    page_title="Data Clenzio",
    page_icon="logo.png",
    layout="wide"
)

with open("logo.png", "rb") as f:
    logo_base64 = base64.b64encode(f.read()).decode()

# ---------------------------
# CSS 
# ---------------------------
st.markdown("""
<style>

/* Background  */
[data-testid="stAppViewContainer"] {
    background-color: #f7f9fb;
}

.block-container {
    padding-top: 2rem;
}

/* Center container */
.center-box {
    text-align: center;
    margin-top: 80px;
}

/* Logo */
.logo {
    width: 130px;
    border-radius: 50%;
    margin-bottom: 20px;
    box-shadow: 0 4px 12px rgba(99,102,241,0.6)
}

/* Welcome text */
.welcome {
    font-size: 18px;
    color: #6c757d;
    
}

/* Title */
.title {
    font-size: 42px;
    font-weight: 700;
    color: #12355b;
    margin-top: 5px;
}

/* Subtitle */
.subtitle {
    font-size: 17px;
    color: #555;
    margin-top: 10px;
}
            
/* BUTTON */
div.stButton > button {
    background-color: #1f4e79;
    color: white;
    border-radius: 6px;
    padding: 0.6rem 1.5rem;
    font-size: 16px;
    font-weight: 600;
    margin-top: 25px;
    transition: 0.3s;
    position: relative;
    left: 40px;   
}

div.stButton > button:hover {
    background-color: #2f70b5;
}

/* Features section */
.feature-box {
    text-align: center;
    margin-top: 60px;
}

.feature-title {
    font-weight: 600;
    color: #1f4e79;
    font-size: 18px;
}

.feature-desc {
    color: #555;
    font-size: 14px;
}

/* Quote */
.quote {
    text-align: center;
    margin-top: 60px;
    color: #6c757d;
    font-style: italic;
}

</style>
""", unsafe_allow_html=True)

# ---------------------------
# MAIN 
# ---------------------------
left, center, right = st.columns([1, 2, 1])

with center:
    st.markdown(f"""
    <div class="center-box">
        <img src="data:image/png;base64,{logo_base64}" class="logo">
        <div class="welcome">Welcome to</div>
        <div class="title">Data Clenzio</div>
        <div class="subtitle">
            Clean, validate & improve datasets for smarter decisions.
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Centered button
    b1, b2, b3 = st.columns([1,1,1])
    with b2:
        if st.button("Get Started"):
            st.switch_page("pages/ClenzioHub.py")

# ---------------------------
# FEATURES SECTION
# ---------------------------

st.write("")
st.write("")

c1, c2, c3 = st.columns(3)

with c1:
    st.markdown("""
    <div class="feature-box">
        <img src="https://cdn.jsdelivr.net/npm/lucide-static/icons/sparkles.svg" width="42">
        <div class="feature-title">Clean</div>
        <div class="feature-desc">Remove duplicates & fix errors</div>
    </div>
    """, unsafe_allow_html=True)

with c2:
    st.markdown("""
    <div class="feature-box">
        <img src="https://cdn.jsdelivr.net/npm/lucide-static/icons/bar-chart-3.svg" width="42">
        <div class="feature-title">Analyze</div>
        <div class="feature-desc">Understand patterns instantly</div>
    </div>
    """, unsafe_allow_html=True)

with c3:
    st.markdown("""
    <div class="feature-box">
        <img src="https://cdn.jsdelivr.net/npm/lucide-static/icons/trending-up.svg" width="42">
        <div class="feature-title">Improve</div>
        <div class="feature-desc">Enhance data quality & accuracy</div>
    </div>
    """, unsafe_allow_html=True)
# ---------------------------
# QUOTE
# ---------------------------
st.markdown("""
<div class="quote">
“Data is messy, insights don't have to be.”
</div>
""", unsafe_allow_html=True)