import streamlit as st
import fitz
import os
import google.generativeai as genai

st.set_page_config(page_title="AI DDR Report Generator", page_icon="📄", layout="wide")

API_KEY = "MY API KEY"
genai.configure(api_key=API_KEY)
model = genai.GenerativeModel("gemini-pro")

IMAGE_FOLDER = "extracted_images"
if not os.path.exists(IMAGE_FOLDER):
    os.makedirs(IMAGE_FOLDER)

def extract_pdf_data(pdf_file, prefix):
    doc = fitz.open(stream=pdf_file.read(), filetype="pdf")
    text = ""
    images = []

    for page_index in range(len(doc)):
        page = doc.load_page(page_index)
        text += page.get_text()

        image_list = page.get_images(full=True)

        for img_index, img in enumerate(image_list):
            xref = img[0]
            base_image = doc.extract_image(xref)

            image_bytes = base_image["image"]
            image_ext = base_image["ext"]

            image_name = f"{IMAGE_FOLDER}/{prefix}_{page_index}_{img_index}.{image_ext}"

            with open(image_name, "wb") as f:
                f.write(image_bytes)

            images.append(image_name)

    return text, images


def generate_ddr(inspection_text, thermal_text):

    prompt = f"""
You are a professional building diagnostics expert.

Generate a Detailed Diagnostic Report (DDR).

Inspection Report:
{inspection_text}

Thermal Report:
{thermal_text}

Rules:
- Do NOT invent facts
- If information missing → write "Not Available"
- If information conflicts → mention clearly
- Use simple client friendly language

Structure:
1 Property Issue Summary
2 Area-wise Observations
3 Probable Root Cause
4 Severity Assessment
5 Recommended Actions
6 Additional Notes
7 Missing Information
"""

    response = model.generate_content(prompt)
    return response.text


st.title("🏢 AI DDR Report Generator")

st.write(
"""
Upload **Inspection Report** and **Thermal Report** to generate a **Detailed Diagnostic Report (DDR)**.
"""
)

inspection_file = st.file_uploader("Upload Inspection Report", type="pdf")
thermal_file = st.file_uploader("Upload Thermal Report", type="pdf")


if st.button("Generate DDR Report"):

    if inspection_file and thermal_file:

        with st.spinner("Processing reports..."):

            inspection_text, inspection_images = extract_pdf_data(
                inspection_file, "inspection"
            )

            thermal_text, thermal_images = extract_pdf_data(
                thermal_file, "thermal"
            )

            ddr_report = generate_ddr(inspection_text, thermal_text)

        st.success("DDR Generated Successfully!")

        st.subheader("Generated DDR Report")
        st.markdown(ddr_report)

        st.subheader("Extracted Images")

        all_images = inspection_images + thermal_images

        if len(all_images) == 0:
            st.write("No images found in reports.")

        for img in all_images:
            st.image(img)

    else:
        st.warning("Please upload both reports.")