import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import io
import requests
import os
import tempfile
from dotenv import load_dotenv
from fpdf import FPDF

# ------------------- LOAD .ENV -------------------
load_dotenv()
BACKEND_URL = os.getenv("BACKEND_URL")

# ------------------- PAGE CONFIG -------------------
st.set_page_config(page_title="Intelligent Data Stories", layout="wide", page_icon="📊")

# ------------------- CSS -------------------
st.markdown("""
<style>
body { background-color: white !important; }
.card { padding:20px; background:white; border-radius:10px; box-shadow:0 4px 12px rgba(0,0,0,0.05); }
.hero-title { font-size:42px; font-weight:800; }
.hero-sub { color:#555; font-size:18px; margin-top:-5px; }
</style>
""", unsafe_allow_html=True)

# ------------------- HERO SECTION -------------------
col1, col2 = st.columns([1.2, 1])
with col1:
    st.markdown("<div class='hero-title'>Transform Data Into <span style='color:#00C2FF'>Intelligent Stories</span></div>", unsafe_allow_html=True)
    st.markdown("<div class='hero-sub'>Upload your CSV file & generate AI insights using Groq LLaMA-3.</div>", unsafe_allow_html=True)

with col2:
    st.image("assets/hero_image.png", width=380)

st.write("---")

# ------------------- FILE UPLOADER -------------------
uploaded = st.file_uploader("Upload CSV", type="csv")

# Convert figure to bytes
def fig_to_bytes(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format="png", bbox_inches="tight")
    buf.seek(0)
    return buf

# ------------------- FIXED PDF GENERATOR -------------------
def create_pdf_report(story, df, images):
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)

    # ---- COVER ----
    pdf.add_page()
    pdf.set_font("Arial", "B", 22)
    pdf.cell(0, 15, "Intelligent Data Stories Report", ln=True, align="C")
    pdf.ln(10)
    pdf.set_font("Arial", "", 14)
    pdf.multi_cell(0, 10, "Automatically generated using Groq LLaMA-3 and Streamlit.")

    # ---- Dataset Overview ----
    pdf.add_page()
    pdf.set_font("Arial", "B", 18)
    pdf.cell(0, 10, "Dataset Overview", ln=True)
    pdf.set_font("Arial", "", 12)
    pdf.multi_cell(0, 8, f"Rows: {df.shape[0]}\nColumns: {df.shape[1]}\n\nColumns List:\n{', '.join(df.columns)}")

    # ---- AI Story ----
    pdf.add_page()
    pdf.set_font("Arial", "B", 18)
    pdf.cell(0, 10, "AI Generated Story", ln=True)
    pdf.set_font("Arial", "", 12)
    pdf.multi_cell(0, 7, story)

    # ---- Add Graph Images (TEMP FILE FIX) ----
    for title, img_bytes in images.items():
        pdf.add_page()
        pdf.set_font("Arial", "B", 16)
        pdf.cell(0, 10, title, ln=True)

        # Write image to temp file, then load into FPDF
        with tempfile.NamedTemporaryFile(delete=False, suffix=".png") as tmp:
            tmp.write(img_bytes.getvalue())
            temp_path = tmp.name

        pdf.image(temp_path, x=10, y=30, w=180)

    output_file = "data_story_report.pdf"
    pdf.output(output_file)
    return output_file

# ------------------- MAIN APP -------------------
if uploaded:
    df = pd.read_csv(uploaded)
    st.success("File uploaded successfully!")
    st.write(f"Rows: {df.shape[0]} | Columns: {df.shape[1]}")

    numeric_cols = df.select_dtypes(include=["number"]).columns.tolist()
    cat_cols = df.select_dtypes(include=["object", "category"]).columns.tolist()

    tab_story, tab_hist, tab_bar, tab_pie, tab_heat, tab_report = st.tabs(
        [" AI Story (Groq)", " Histogram", " Bar Chart", " Pie Chart", " Heatmap", " Download Report"]
    )

    # ---------------- AI STORY TAB ----------------
    with tab_story:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.subheader("AI Generated Story (Groq LLaMA-3)")

        if st.button("Generate Story Using Groq"):
            with st.spinner("Generating story..."):
                files = {
                    "file": (uploaded.name, uploaded.getvalue(), uploaded.type)
                }

                try:
                    response = requests.post(
                        f"{BACKEND_URL}/api/generate_story",
                        files=files,
                        timeout=60
                    )

                    if response.ok:
                        data = response.json()
                        story = data.get("story") or response.text
                        st.session_state["story_text"] = story
                        st.success("Story generated successfully!")
                        st.write(story)
                    else:
                        st.error(f"Backend Error {response.status_code}: {response.text}")

                except Exception as e:
                    st.error(f"Error: {e}")

        st.markdown("</div>", unsafe_allow_html=True)

    # ---------------- HISTOGRAM ----------------
    with tab_hist:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        if numeric_cols:
            col = st.selectbox("Choose numeric column", numeric_cols)
            fig, ax = plt.subplots()
            ax.hist(df[col].dropna(), bins=25, color="#00AEEF")
            st.pyplot(fig)
            st.download_button("Download Histogram", fig_to_bytes(fig), "histogram.png")
        st.markdown("</div>", unsafe_allow_html=True)

    # ---------------- BAR CHART ----------------
    with tab_bar:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        if cat_cols:
            col = st.selectbox("Choose category column", cat_cols)
            fig, ax = plt.subplots()
            df[col].value_counts().plot(kind="bar", color="#00C2FF", ax=ax)
            st.pyplot(fig)
            st.download_button("Download Bar Chart", fig_to_bytes(fig), "bar_chart.png")
        st.markdown("</div>", unsafe_allow_html=True)

    # ---------------- PIE CHART ----------------
    with tab_pie:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        if cat_cols:
            col = st.selectbox("Choose column", cat_cols)
            fig, ax = plt.subplots()
            df[col].value_counts().head(6).plot.pie(autopct="%1.1f%%", ax=ax)
            ax.set_ylabel("")
            st.pyplot(fig)
            st.download_button("Download Pie Chart", fig_to_bytes(fig), "pie_chart.png")
        st.markdown("</div>", unsafe_allow_html=True)

    # ---------------- HEATMAP ----------------
    with tab_heat:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        if len(numeric_cols) >= 2:
            fig, ax = plt.subplots()
            sns.heatmap(df[numeric_cols].corr(), annot=True, cmap="Blues", ax=ax)
            st.pyplot(fig)
            st.download_button("Download Heatmap", fig_to_bytes(fig), "heatmap.png")
        st.markdown("</div>", unsafe_allow_html=True)

    # ---------------- PDF REPORT TAB ----------------
    with tab_report:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.subheader("Download Full Report (PDF)")

        if "story_text" not in st.session_state:
            st.info("Generate the AI story first.")
        else:
            if st.button("Download Full Report"):
                with st.spinner("Creating PDF report..."):

                    images = {}

                    # Histogram
                    if numeric_cols:
                        fig, ax = plt.subplots()
                        ax.hist(df[numeric_cols[0]].dropna(), bins=25, color="#00AEEF")
                        images["Histogram"] = fig_to_bytes(fig)

                    # Bar chart
                    if cat_cols:
                        fig, ax = plt.subplots()
                        df[cat_cols[0]].value_counts().plot(kind="bar", color="#00C2FF", ax=ax)
                        images["Bar Chart"] = fig_to_bytes(fig)

                    # Pie chart
                    if cat_cols:
                        fig, ax = plt.subplots()
                        df[cat_cols[0]].value_counts().head(6).plot.pie(autopct="%1.1f%%", ax=ax)
                        ax.set_ylabel("")
                        images["Pie Chart"] = fig_to_bytes(fig)

                    # Heatmap
                    if len(numeric_cols) >= 2:
                        fig, ax = plt.subplots()
                        sns.heatmap(df[numeric_cols].corr(), annot=True, cmap="Blues", ax=ax)
                        images["Heatmap"] = fig_to_bytes(fig)

                    # Generate PDF
                    pdf_path = create_pdf_report(
                        st.session_state["story_text"],
                        df,
                        images
                    )

                    with open(pdf_path, "rb") as f:
                        st.download_button("Download PDF Report", f, file_name="data_story_report.pdf", mime="application/pdf")

        st.markdown("</div>", unsafe_allow_html=True)

else:
    st.info("Upload a CSV file to begin.")
