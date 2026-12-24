"""Vehicle CR book information extractor (PaddleOCR).

A newer version that also reads driving licences and passports is in the
COMMON_OCR repository.
"""
import hashlib
import io

import numpy as np
import streamlit as st
from PIL import Image, ImageOps

from cr_parser import LABELS, extract_details

st.set_page_config(page_title="CR Book Extractor", page_icon="🚗", layout="wide",
                   initial_sidebar_state="expanded")


@st.cache_resource(show_spinner="Loading the OCR model (first run only)...")
def get_ocr():
    """Load PaddleOCR once, not on every click (it is slow to start)."""
    from paddleocr import PaddleOCR

    return PaddleOCR(lang="en", use_gpu=False)


def run_ocr(image: Image.Image):
    """PaddleOCR lines for the page, or [] when no text is found (it returns None then)."""
    result = get_ocr().ocr(np.array(image), rec=True)
    return (result or [None])[0] or []


st.title("Vehicle Registration Information extractor 🚗📋")
st.caption("Images are processed in memory only and are not saved.")

if "field_values" not in st.session_state:
    st.session_state["field_values"] = {label: "" for label in LABELS}

col1, col2 = st.columns([2, 3])

with col1:
    st.write("Upload an image of a vehicle CR book:")
    uploaded_image = st.file_uploader("Choose an image file", type=["jpg", "jpeg", "png"])
    if uploaded_image is not None:
        data = uploaded_image.getvalue()
        image = ImageOps.exif_transpose(Image.open(io.BytesIO(data))).convert("RGB")
        st.image(image, caption="Uploaded Image", use_container_width=True)

        # Read each new image once. The old code called experimental_rerun()
        # after reading, which read the same image again and looped forever.
        digest = hashlib.sha1(data).hexdigest()
        if st.session_state.get("processed") != digest:
            with st.spinner("Reading the CR book..."):
                try:
                    st.session_state["field_values"] = extract_details(run_ocr(image))
                    st.session_state["processed"] = digest
                except Exception as exc:
                    st.error(f"Could not read the image: {exc}")

with col2:
    st.write("Extracted Details")
    with st.form(key="extracted_details_form"):
        values = {}
        for label in LABELS:
            current = st.session_state["field_values"].get(label, "")
            if "\n" in current:
                values[label] = st.text_area(label, current, height=80)
            else:
                values[label] = st.text_input(label, current)
        if st.form_submit_button("Submit"):
            st.session_state["field_values"] = values
            st.success("Details saved for this session.")
            st.json(values)
