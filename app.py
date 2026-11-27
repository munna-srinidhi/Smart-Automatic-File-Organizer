# ==========================================
# SMART AUTOMATIC FILE ORGANIZER
# Main Application: app.py
# ==========================================

import streamlit as st
import pandas as pd

from pathlib import Path
from organizer import create_plan, organize_files


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Smart File Organizer",
    page_icon="📁",
    layout="wide"
)


# ==========================================
# CUSTOM CSS
# ==========================================

st.markdown("""
<style>

.main {
    background-color: #f5f7fb;
}

.title {
    font-size: 35px;
    font-weight: bold;
    color: #243b64;
}

.subtitle {
    color: #64748b;
    font-size: 16px;
}

.stButton > button {
    width: 100%;
    border-radius: 10px;
    height: 45px;
    font-weight: bold;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# HEADER
# ==========================================

st.markdown(
    '<div class="title">📁 Smart Automatic File Organizer</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Organize your files smartly, safely and automatically.</div>',
    unsafe_allow_html=True
)

st.divider()


# ==========================================
# SESSION STATE
# ==========================================

if "plan" not in st.session_state:
    st.session_state.plan = None

if "source" not in st.session_state:
    st.session_state.source = None

if "results" not in st.session_state:
    st.session_state.results = None


# ==========================================
# FOLDER SETTINGS
# ==========================================

st.subheader("⚙️ Folder Settings")

col1, col2 = st.columns(2)

with col1:

    source_folder = st.text_input(
        "📂 Select Source Folder",
        value=str(Path.home() / "Downloads"),
        help="Folder containing the files to organize."
    )

with col2:

    destination_folder = st.text_input(
        "📁 Select Destination Folder",
        value=str(Path.home() / "Organized_Files"),
        help="Folder where organized files will be stored."
    )


st.info(
    "🔒 Your files will not be moved until you review "
    "the preview and confirm the operation."
)


# ==========================================
# SCAN FILES
# ==========================================

st.subheader("🔍 Scan Your Files")

if st.button("Scan Files", type="primary"):

    try:

        source = Path(source_folder).expanduser().resolve()
        destination = Path(destination_folder).expanduser().resolve()

        if source == destination:
            st.error("Source and destination cannot be the same.")

        elif source in destination.parents or destination in source.parents:
            st.error(
                "For safety, choose separate folders. "
                "Source and destination must not contain each other."
            )

        else:

            plan = create_plan(str(source))

            st.session_state.plan = plan
            st.session_state.source = str(source)
            st.session_state.results = None

            st.success(
                f"Successfully scanned {len(plan)} files!"
            )

    except Exception as error:

        st.error(f"Scanning failed: {error}")


# ==========================================
# FILE PREVIEW
# ==========================================

if st.session_state.plan is not None:

    plan = st.session_state.plan

    st.divider()

    st.subheader("📊 File Organization Preview")

    if len(plan) == 0:

        st.warning("No files found in the selected folder.")

    else:

        df = pd.DataFrame([
            {
                "File Name": item["name"],
                "Category": item["category"]
            }
            for item in plan
        ])

        # Dashboard metrics

        total_files = len(plan)

        total_categories = df["Category"].nunique()

        duplicates = sum(
            item["category"] == "Duplicates"
            for item in plan
        )

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "📄 Total Files",
            total_files
        )

        col2.metric(
            "📁 Categories",
            total_categories
        )

        col3.metric(
            "🔁 Duplicate Files",
            duplicates
        )

        # Preview table

        st.markdown("### 📋 File Details")

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

        # Category chart

        st.markdown("### 📈 Category Analysis")

        summary = df["Category"].value_counts()

        st.bar_chart(summary)

        st.divider()

        # Confirmation

        st.subheader("🚀 Organize Your Files")

        st.warning(
            "Please verify the preview before moving files. "
            "Duplicate files are moved to a separate folder; "
            "they are not automatically deleted."
        )

        confirmation = st.checkbox(
            "I reviewed the file preview and confirm organization."
        )

        if st.button(
            "Organize Files Now",
            type="primary",
            disabled=not confirmation or not plan
        ):

            try:

                source = Path(
                    st.session_state.source
                ).resolve()

                destination = Path(
                    destination_folder
                ).expanduser().resolve()

                if source == destination:
                    st.error("Invalid destination folder.")

                elif (
                    source in destination.parents
                    or destination in source.parents
                ):
                    st.error(
                        "Choose a separate destination folder."
                    )

                else:

                    with st.spinner("Organizing your files..."):

                        moved, errors = organize_files(
                            str(source),
                            str(destination),
                            plan
                        )

                    st.session_state.results = {
                        "moved": moved,
                        "errors": errors
                    }

                    st.session_state.plan = None

                    st.rerun()

            except Exception as error:

                st.error(f"Organization failed: {error}")


# ==========================================
# ORGANIZATION RESULTS
# ==========================================

if st.session_state.results is not None:

    results = st.session_state.results

    moved = results["moved"]
    errors = results["errors"]

    st.divider()

    st.subheader("✅ Organization Results")

    st.success(
        f"Successfully organized {len(moved)} files!"
    )

    if moved:

        results_df = pd.DataFrame(moved)

        st.dataframe(
            results_df,
            use_container_width=True,
            hide_index=True
        )

        csv_data = results_df.to_csv(index=False).encode("utf-8")

        st.download_button(
            label="⬇️ Download Organization Report",
            data=csv_data,
            file_name="organization_report.csv",
            mime="text/csv"
        )

    if errors:

        st.warning(
            f"{len(errors)} files could not be organized."
        )

        st.dataframe(
            pd.DataFrame(errors),
            use_container_width=True,
            hide_index=True
        )

    if st.button("🔄 Start New Organization"):

        st.session_state.plan = None
        st.session_state.results = None
        st.rerun()


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.markdown(
    "<center>Made with ❤️ using Python and Streamlit</center>",
    unsafe_allow_html=True
)