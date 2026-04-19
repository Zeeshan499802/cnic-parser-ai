import streamlit as st
import google.generativeai as genai
from PIL import Image
import json
import os

# --- Google AI Studio Configuration ---
# Replace with your actual API key
GOOGLE_API_KEY = "YOUR_GOOGLE_API_KEY"
genai.configure(api_key="")

# Use Gemini 1.5 Flash for speed and excellent OCR/Vision capabilities
model = genai.GenerativeModel('models/gemini-2.5-flash')

def parse_cnic_with_gemini(image):
    """Sends image to Google Gemini to extract CNIC fields."""
    prompt = """
    Extract the following information from this Pakistani CNIC image into a valid JSON object:
    - full_name
    - father_or_husband_name
    - cnic_number (format: 00000-0000000-0)
    - gender
    - date_of_birth
    - date_of_issue
    - date_of_expiry
    
    If any field is blurry or not found, return null for that field. 
    Return ONLY the JSON object.
    """
    
    # Gemini handles PIL images directly
    response = model.generate_content([prompt, image])
    
    # Clean up the response to extract JSON
    text_response = response.text.strip()
    if "```json" in text_response:
        text_response = text_response.split("```json")[1].split("```")[0]
    
    return json.loads(text_response)

# --- Streamlit UI Setup ---
st.set_page_config(page_title="Gemini CNIC Scanner", layout="wide", page_icon="🆔")

# Custom CSS for a professional look
st.markdown("""
    <style>
    .stApp { background-color: #f8f9fa; }
    .main-card { background: white; padding: 30px; border-radius: 15px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); }
    .label { color: #6c757d; font-size: 0.9rem; font-weight: 500; margin-bottom: 2px; }
    .value { color: #212529; font-size: 1.1rem; font-weight: 600; margin-bottom: 15px; border-bottom: 1px solid #dee2e6; padding-bottom: 5px; }
    .header-text { color: #1a73e8; font-weight: 800; }
    </style>
    """, unsafe_allow_html=True)

st.markdown('<h1 class="header-text">🆔 AI CNIC Data Extractor</h1>', unsafe_allow_html=True)
st.write("Powered by Google Gemini 1.5 Flash Vision")
st.divider()

uploaded_file = st.file_uploader("Upload CNIC Front Side (JPG/PNG)", type=["jpg", "jpeg", "png"])

if uploaded_file:
    col_left, col_right = st.columns([1, 1], gap="large")
    
    img = Image.open(uploaded_file)
    
    with col_left:
        st.image(img, caption="Scan Preview", use_container_width=True)
    
    with col_right:
        if st.button("🚀 Process Identity Card", use_container_width=True):
            with st.spinner("Gemini is reading the card..."):
                try:
                    data = parse_cnic_with_gemini(img)
                    
                    st.markdown('<div class="main-card">', unsafe_allow_html=True)
                    st.subheader("Extracted Information")
                    
                    # Mapping for display
                    display_map = {
                        "Name": "full_name",
                        "Father/Husband Name": "father_or_husband_name",
                        "Identity Number": "cnic_number",
                        "Gender": "gender",
                        "Date of Birth": "date_of_birth",
                        "Expiry Date": "date_of_expiry"
                    }
                    
                    for label, key in display_map.items():
                        st.markdown(f'<p class="label">{label}</p>', unsafe_allow_html=True)
                        st.markdown(f'<p class="value">{data.get(key, "Not Detected")}</p>', unsafe_allow_html=True)
                    
                    st.markdown('</div>', unsafe_allow_html=True)
                    st.balloons()
                    
                except Exception as e:
                    st.error(f"Error: {str(e)}")
                    st.info("Ensure your API key is correct and the image is clear.")