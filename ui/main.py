
import os
import requests
import streamlit as st

# Page configuration
st.set_page_config(
    page_title="Mission Control",
    page_icon="🖥️",
    layout="centered"
)

# API address
API_URL = os.getenv(
    "API_URL",
    "http://127.0.0.1:8081"
)

# Interface
st.title("🖥️ Mission Control - Support IT")

st.write(
    "Intelligent IT incident classification system"
)

st.divider()

text = st.text_area(
    "Describe your fictitious IT incident:",
    max_chars=500,
    placeholder="Example: server down"
)

if st.button("Classify Incident", type="primary"):

    if len(text.strip()) < 3:
        st.warning("Please enter at least 3 characters.")

    else:
        try:
            response = requests.post(
                API_URL + "/classify",
                json={"description": text},
                timeout=5
            )

            response.raise_for_status()

            result = response.json()

            st.success("Classification completed!")

            st.subheader("Classification Results")

            col1, col2 = st.columns(2)

            with col1:
                st.metric(
                    "Category",
                    result["category"]
                )

            with col2:
                st.metric(
                    "Priority",
                    result["priority"]
                )

            st.write("Cache status:", result["cache"])

            st.json(result)

        except requests.RequestException as e:
            st.error(f"API inaccessible: {e}")
