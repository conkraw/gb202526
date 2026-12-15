from __future__ import annotations
import re
import streamlit as st
import pandas as pd
from io import BytesIO
from docx import Document
import pytz

import re
from dataclasses import dataclass
from io import BytesIO
from typing import Iterable
from urllib.parse import urlencode


st.set_page_config(
    page_title="REDCap Formatter",
    layout="wide"
)

PRECEPTOR_EVALUATION_LINK_CREATOR = "Preceptor Evaluation Link Creator"


def render_preceptor_evaluation_link_creator() -> None:
    """Create pre-filled REDCap evaluation links for non-OASIS preceptors."""
    st.title("Preceptor REDCap Evaluation Link Creator")
    st.caption("For preceptors who do not yet have OASIS access.")

    survey_codes = {
        "Observed History and Physical": "8C7DLPNX8LT9HTJP",
        "Clinical Assessment of Student": "C7EJ3MPDMCMCFJEP",
    }

    with st.form("preceptor_evaluation_link_form"):
        evaluation_form = st.selectbox(
            "Evaluation form",
            list(survey_codes),
        )
        preceptor_name = st.text_input("Preceptor name")
        student_name = st.text_input("Student name")
        submitted = st.form_submit_button("Generate link", type="primary")

    if not submitted:
        return

    preceptor_name = preceptor_name.strip()
    student_name = student_name.strip()

    if not preceptor_name or not student_name:
        st.error("Enter both the preceptor name and student name.")
        return

    query = urlencode(
        {
            "s": survey_codes[evaluation_form],
            "preceptor": preceptor_name,
            "student": student_name,
        }
    )
    generated_link = f"https://redcap.ctsi.psu.edu/surveys/?{query}"

    st.subheader("Generated link")
    st.markdown(f"[Open the REDCap evaluation form]({generated_link})")
    st.code(generated_link, language="text")


# choose which instrument you want to format
instrument = st.sidebar.selectbox(
    "Select instrument",
    [
        "OASIS Evaluation",
        "Checklist Entry",
        "Preceptor Matching",
        "NBME Scores",
        "Roster_HMC",
        "Roster_KP",
        "Roster_Updater",
        "Oasis Reminder",
        PRECEPTOR_EVALUATION_LINK_CREATOR,
        "Session Feedback Link Creator",
        "Session Feedback Summary Creator",
    ],
)

# ---------------------------------------------------------
# Hide general REDCap header for selected instruments
# ---------------------------------------------------------

HIDE_MAIN_HEADER_FOR = {
    PRECEPTOR_EVALUATION_LINK_CREATOR,
    "Session Feedback Link Creator",
    "Session Feedback Summary Creator",
}

if instrument not in HIDE_MAIN_HEADER_FOR:

    st.title("🔄 REDCap Instruments Formatter")

    st.markdown(
        "[Open REDCap Data Import]"
        "(https://redcap.ctsi.psu.edu/redcap_v15.5.35/index.php?"
        "pid=19389&route=DataImportController:index)"
    )




# Each dropdown section lives in its own file in the instruments folder.
# Select the matching module and call render() on every Streamlit rerun.
# Imports alone would not rerun a section after the first visit.
from importlib import import_module

INSTRUMENT_MODULES = {
    'OASIS Evaluation': 'oasis_evaluation',
    'Checklist Entry': 'checklist_entry',
    'Preceptor Matching': 'preceptor_matching',
    'NBME Scores': 'nbme_scores',
    'Roster_HMC': 'roster_hmc',
    'Roster_KP': 'roster_kp',
    'Roster_Updater': 'roster_updater',
    'Oasis Reminder': 'oasis_reminder',
    'Session Feedback Link Creator': 'session_feedback_link_creator',
    'Session Feedback Summary Creator': 'session_feedback_summary_creator',
}

if instrument == PRECEPTOR_EVALUATION_LINK_CREATOR:
    render_preceptor_evaluation_link_creator()
else:
    selected_module = import_module(f"instruments.{INSTRUMENT_MODULES[instrument]}")
    selected_module.render()
