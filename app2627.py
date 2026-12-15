from __future__ import annotations
import base64
import re
from html import escape
import streamlit as st
from streamlit.components.v1 import html as components_html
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
OBSERVED_HP = "Observed History and Physical"
CLINICAL_ASSESSMENT = "Clinical Assessment of Student"

EVALUATION_SURVEY_CODES = {
    OBSERVED_HP: "8C7DLPNX8LT9HTJP",
    CLINICAL_ASSESSMENT: "C7EJ3MPDMCMCFJEP",
}


def build_evaluation_link(
    evaluation_form: str,
    preceptor_name: str,
    student_name: str,
) -> str:
    query = urlencode(
        {
            "s": EVALUATION_SURVEY_CODES[evaluation_form],
            "preceptor": preceptor_name,
            "student": student_name,
        }
    )
    return f"https://redcap.ctsi.psu.edu/surveys/?{query}"


def build_opt_out_link(preceptor_name: str) -> str:
    query = urlencode(
        {
            "s": "FJYYH3EPMEK7R48L",
            "preceptor_name": preceptor_name,
        }
    )
    return f"https://redcap.ctsi.psu.edu/surveys/?{query}"


def build_email_footer_html(opt_out_link: str) -> str:
    safe_opt_out_link = escape(opt_out_link, quote=True)
    link_style = "color:#0563C1;font-weight:600;text-decoration:underline;"
    return f"""
  <div style="margin-top:16px;">Best regards,</div>
  <div style="margin-top:4px;"><strong>The Pediatric Clerkship Team</strong></div>
  <div>Jennifer Shook, Conrad Krawiec, Sarah Miller</div>

  <div style="margin-top:16px;padding-top:12px;border-top:1px solid #D9E2F3;font-size:10pt;color:#5F6368;">
    If you prefer to opt out of the additional Pediatric Clerkship evaluation reminders, please click the link below to indicate your preference.
  </div>

  <div style="margin-top:8px;font-size:10pt;">
    <a href="{safe_opt_out_link}" style="{link_style}">Opt Out of Pediatric Clerkship Evaluation Reminders</a>
  </div>
""".strip()


def build_email_footer_text(opt_out_link: str) -> str:
    return "\n\n".join(
        [
            "Best regards,\n\nThe Pediatric Clerkship Team\nJennifer Shook, Conrad Krawiec, Sarah Miller",
            "If you prefer to opt out of the additional Pediatric Clerkship evaluation reminders, please use the link below to indicate your preference.\n\nOpt Out of Pediatric Clerkship Evaluation Reminders:\n"
            + opt_out_link,
        ]
    )


def build_observed_hp_email(
    preceptor_name: str,
    student_name: str,
    blank_form_link: str,
    quick_review_link: str,
) -> tuple[str, str, str]:
    safe_preceptor = escape(preceptor_name)
    safe_student = escape(student_name)
    safe_blank_link = escape(blank_form_link, quote=True)
    safe_quick_link = escape(quick_review_link, quote=True)
    opt_out_link = build_opt_out_link(preceptor_name)
    footer_html = build_email_footer_html(opt_out_link)
    footer_text = build_email_footer_text(opt_out_link)
    font_style = (
        "font-family:Aptos,Calibri,Arial,sans-serif;"
        "font-size:11pt;line-height:1.5;color:#202124;"
    )
    link_style = "color:#0563C1;font-weight:600;text-decoration:underline;"
    subject = f"Pediatric Clerkship: Observed H&P Evaluation for {student_name}"

    email_html = f"""
<div style="{font_style}">
  <div>Dear {safe_preceptor},</div>

  <div style="margin-top:10px;">
    Thank you for working with {safe_student} during the Pediatric Clerkship. We truly appreciate your role in supporting student learning and development.
  </div>

  <div style="margin-top:12px;">
    The student indicated that you observed a history and physical (H&amp;P) encounter. However, we have not yet received the corresponding formative assessment in our system. Occasionally there may be a delay in processing, so if you have already submitted this evaluation, please feel free to disregard this message.
  </div>

  <div style="margin-top:12px;">
    Direct observation of the history and physical examination is an important part of the clerkship experience and an accreditation requirement. We are asked to document each observed H&amp;P encounter, and the evaluation can be brief. Simply indicate whether the student met expectations for their level of training.
  </div>

  <div style="margin-top:12px;">
    To make this as easy as possible, we have included two options:
  </div>

  <div style="margin-top:14px;color:#1F4E79;">
    <strong>Option 1: Blank Evaluation Form</strong>
  </div>

  <div style="margin-top:6px;">
    Complete a blank evaluation form if you would like to provide more detailed feedback about the student's performance. The student and preceptor names are already filled in for convenience.
  </div>

  <div style="margin-top:8px;">
    <a href="{safe_blank_link}" style="{link_style}">Open Blank Form</a>
  </div>

  <div style="margin-top:14px;color:#1F4E79;">
    <strong>Option 2: Quick Review Form</strong>
  </div>

  <div style="margin-top:6px;">
    Review and submit a pre-completed form indicating the student met expectations for their level of training. This option requires only a quick review and submission.
  </div>

  <div style="margin-top:8px;">
    <a href="{safe_quick_link}" style="{link_style}">Open Quick Review Form</a>
  </div>

  <div style="margin-top:12px;">
    Our goal is to make documentation straightforward while allowing you to focus your time and feedback where it has the greatest impact on learner growth.
  </div>

  <div style="margin-top:12px;">
    If you did not observe a history and physical examination for this student, please reply to let us know so we can correct our records.
  </div>

  <div style="margin-top:12px;">
    If we do not hear otherwise, we will assume the observation occurred as reported by the student and will record the requirement as fulfilled.
  </div>

  <div style="margin-top:16px;">
    Thank you again for your teaching and for the meaningful role you play in our students' development.
  </div>

  {footer_html}
</div>
""".strip()

    plain_text = "\n\n".join(
        [
            f"Dear {preceptor_name},",
            f"Thank you for working with {student_name} during the Pediatric Clerkship. We truly appreciate your role in supporting student learning and development.",
            "The student indicated that you observed a history and physical (H&P) encounter. However, we have not yet received the corresponding formative assessment in our system. Occasionally there may be a delay in processing, so if you have already submitted this evaluation, please feel free to disregard this message.",
            "Direct observation of the history and physical examination is an important part of the clerkship experience and an accreditation requirement. We are asked to document each observed H&P encounter, and the evaluation can be brief. Simply indicate whether the student met expectations for their level of training.",
            "To make this as easy as possible, we have included two options:",
            "Option 1: Blank Evaluation Form\n\nComplete a blank evaluation form if you would like to provide more detailed feedback about the student's performance. The student and preceptor names are already filled in for convenience.\n\nOpen Blank Form:\n"
            + blank_form_link,
            "Option 2: Quick Review Form\n\nReview and submit a pre-completed form indicating the student met expectations for their level of training. This option requires only a quick review and submission.\n\nOpen Quick Review Form:\n"
            + quick_review_link,
            "Our goal is to make documentation straightforward while allowing you to focus your time and feedback where it has the greatest impact on learner growth.",
            "If you did not observe a history and physical examination for this student, please reply to let us know so we can correct our records.",
            "If we do not hear otherwise, we will assume the observation occurred as reported by the student and will record the requirement as fulfilled.",
            "Thank you again for your teaching and for the meaningful role you play in our students' development.",
            footer_text,
        ]
    )
    return subject, email_html, plain_text


def build_clinical_assessment_email(
    preceptor_name: str,
    student_name: str,
    blank_form_link: str,
) -> tuple[str, str, str]:
    safe_preceptor = escape(preceptor_name)
    safe_student = escape(student_name)
    safe_blank_link = escape(blank_form_link, quote=True)
    opt_out_link = build_opt_out_link(preceptor_name)
    footer_html = build_email_footer_html(opt_out_link)
    footer_text = build_email_footer_text(opt_out_link)
    font_style = (
        "font-family:Aptos,Calibri,Arial,sans-serif;"
        "font-size:11pt;line-height:1.5;color:#202124;"
    )
    link_style = "color:#0563C1;font-weight:600;text-decoration:underline;"
    subject = f"Pediatric Clerkship: Clinical Assessment for {student_name}"

    email_html = f"""
<div style="{font_style}">
  <div>Dear {safe_preceptor},</div>

  <div style="margin-top:10px;">
    Thank you for working with {safe_student} during the Pediatric Clerkship. We truly appreciate the time and effort you dedicate to teaching and supporting our students.
  </div>

  <div style="margin-top:12px;">
    Our records indicate that you were asked by this student to complete an evaluation, but we have not yet received it. If you have already submitted the evaluation, please feel free to disregard this message, as there may be a brief delay in processing.
  </div>

  <div style="margin-top:12px;">
    When you have a moment, we would greatly appreciate you completing the Clinical Assessment of Student form in your Oasis account. Your feedback plays an important role in helping ensure students receive a fair, thoughtful, and complete evaluation of their clinical work.
  </div>

  <div style="margin-top:12px;">
    You may complete the form directly in Oasis or, for your convenience, use the link below to open the evaluation form without logging in. If you use the link, your responses will be securely submitted to Oasis on your behalf.
  </div>

  <div style="margin-top:10px;">
    <a href="{safe_blank_link}" style="{link_style}">Open Blank Form</a>
  </div>

  <div style="margin-top:12px;">
    If you did not work with this student, please reply to let us know so we can update our records.
  </div>

  <div style="margin-top:16px;">
    Thank you again for your continued teaching and support of our students. It truly makes a difference in their learning and development.
  </div>

  {footer_html}
</div>
""".strip()

    plain_text = "\n\n".join(
        [
            f"Dear {preceptor_name},",
            f"Thank you for working with {student_name} during the Pediatric Clerkship. We truly appreciate the time and effort you dedicate to teaching and supporting our students.",
            "Our records indicate that you were asked by this student to complete an evaluation, but we have not yet received it. If you have already submitted the evaluation, please feel free to disregard this message, as there may be a brief delay in processing.",
            "When you have a moment, we would greatly appreciate you completing the Clinical Assessment of Student form in your Oasis account. Your feedback plays an important role in helping ensure students receive a fair, thoughtful, and complete evaluation of their clinical work.",
            "You may complete the form directly in Oasis or, for your convenience, use the link below to open the evaluation form without logging in. If you use the link, your responses will be securely submitted to Oasis on your behalf.",
            "Open Blank Form:\n" + blank_form_link,
            "If you did not work with this student, please reply to let us know so we can update our records.",
            "Thank you again for your continued teaching and support of our students. It truly makes a difference in their learning and development.",
            footer_text,
        ]
    )
    return subject, email_html, plain_text


def build_email_draft(
    evaluation_form: str,
    preceptor_name: str,
    student_name: str,
    blank_form_link: str,
    quick_review_link: str = "",
) -> tuple[str, str, str]:
    if evaluation_form == OBSERVED_HP:
        return build_observed_hp_email(
            preceptor_name,
            student_name,
            blank_form_link,
            quick_review_link,
        )
    return build_clinical_assessment_email(
        preceptor_name,
        student_name,
        blank_form_link,
    )


def render_email_copy_button(email_html: str, plain_text: str) -> None:
    html_payload = base64.b64encode(email_html.encode("utf-8")).decode("ascii")
    text_payload = base64.b64encode(plain_text.encode("utf-8")).decode("ascii")

    components_html(
        f"""
<div style="font-family:Aptos,Calibri,Arial,sans-serif;display:flex;align-items:center;gap:12px;">
  <button id="copy-email" style="background:#1F4E79;color:white;border:0;border-radius:5px;padding:9px 15px;font-size:14px;font-weight:600;cursor:pointer;">
    Copy formatted email
  </button>
  <span id="copy-status" style="font-size:13px;color:#4B5563;"></span>
</div>
<script>
function decodeBase64Utf8(value) {{
  const bytes = Uint8Array.from(atob(value), character => character.charCodeAt(0));
  return new TextDecoder().decode(bytes);
}}

const emailHtml = decodeBase64Utf8("{html_payload}");
const emailText = decodeBase64Utf8("{text_payload}");
const copyButton = document.getElementById("copy-email");
const copyStatus = document.getElementById("copy-status");

async function copyFormattedEmail() {{
  try {{
    if (navigator.clipboard && window.ClipboardItem) {{
      const item = new ClipboardItem({{
        "text/html": new Blob([emailHtml], {{ type: "text/html" }}),
        "text/plain": new Blob([emailText], {{ type: "text/plain" }})
      }});
      await navigator.clipboard.write([item]);
    }} else {{
      throw new Error("Rich clipboard unavailable");
    }}
    copyStatus.textContent = "Copied. Paste it into Outlook.";
  }} catch (error) {{
    const temporaryEmail = document.createElement("div");
    temporaryEmail.innerHTML = emailHtml;
    temporaryEmail.setAttribute("contenteditable", "true");
    temporaryEmail.style.position = "fixed";
    temporaryEmail.style.left = "-10000px";
    temporaryEmail.style.top = "0";
    document.body.appendChild(temporaryEmail);

    const range = document.createRange();
    range.selectNodeContents(temporaryEmail);
    const selection = window.getSelection();
    selection.removeAllRanges();
    selection.addRange(range);
    const copied = document.execCommand("copy");
    selection.removeAllRanges();
    temporaryEmail.remove();

    copyStatus.textContent = copied
      ? "Copied. Paste it into Outlook."
      : "Select the preview below and copy it manually.";
  }}
}}

copyButton.addEventListener("click", copyFormattedEmail);
</script>
""",
        height=55,
    )


def render_preceptor_evaluation_link_creator() -> None:
    """Create pre-filled REDCap evaluation links for non-OASIS preceptors."""
    st.title("Preceptor REDCap Evaluation Link Creator")
    st.caption("For preceptors who do not yet have OASIS access.")

    evaluation_form = st.selectbox(
        "Evaluation form",
        list(EVALUATION_SURVEY_CODES),
    )

    with st.form("preceptor_evaluation_link_form"):
        preceptor_name = st.text_input("Preceptor name")
        student_name = st.text_input("Student name")
        quick_review_link = ""
        if evaluation_form == OBSERVED_HP:
            quick_review_link = st.text_input(
                "Quick Review Form link",
                help=(
                    "Paste the pre-completed quick-review link. It will be "
                    "included as Option 2 in the email."
                ),
            )
        submitted = st.form_submit_button(
            "Generate link and email draft",
            type="primary",
        )

    if not submitted:
        return

    preceptor_name = preceptor_name.strip()
    student_name = student_name.strip()

    if not preceptor_name or not student_name:
        st.error("Enter both the preceptor name and student name.")
        return

    generated_link = build_evaluation_link(
        evaluation_form,
        preceptor_name,
        student_name,
    )

    st.subheader("Generated link")
    st.markdown(f"[Open the REDCap evaluation form]({generated_link})")
    st.code(generated_link, language="text")

    quick_review_link = quick_review_link.strip()
    if evaluation_form == OBSERVED_HP and not quick_review_link:
        st.warning(
            "Paste the Quick Review Form link above to generate the complete "
            "observed H&P email."
        )
        return

    if quick_review_link and not quick_review_link.lower().startswith(
        ("https://", "http://")
    ):
        st.error("Enter a complete Quick Review Form link beginning with https://.")
        return

    subject, email_html, plain_text = build_email_draft(
        evaluation_form=evaluation_form,
        preceptor_name=preceptor_name,
        student_name=student_name,
        blank_form_link=generated_link,
        quick_review_link=quick_review_link,
    )

    st.subheader("Outlook email draft")
    st.markdown("Subject")
    st.code(subject, language="text")
    render_email_copy_button(email_html, plain_text)
    st.caption(
        "Use the button above, then paste into Outlook. If clipboard access is "
        "blocked, select the preview and copy it manually."
    )
    st.markdown(
        (
            '<div style="max-width:820px;border:1px solid #D9E2F3;'
            'border-radius:7px;padding:24px;background:#FFFFFF;">'
            f"{email_html}</div>"
        ),
        unsafe_allow_html=True,
    )

    with st.expander("Plain-text version"):
        st.text_area(
            "Email body",
            value=plain_text,
            height=420,
            label_visibility="collapsed",
        )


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
