
import streamlit as st
from predict import predict_url

# Page configuration
st.set_page_config(
    page_title="PhishGuard",
    page_icon="🛡️",
    layout="centered"
)

# Custom styling
st.markdown("""
<style>
.main {
    background-color: #0e1117;
}
.title {
    text-align: center;
    font-size: 42px;
    font-weight: bold;
    color: #38bdf8;
}
.subtitle {
    text-align: center;
    color: #aaaaaa;
    font-size: 16px;
}
</style>
""", unsafe_allow_html=True)

# Header
st.markdown('<p class="title">🛡️ PhishGuard</p>',
            unsafe_allow_html=True)

st.markdown(
    '<p class="subtitle">AI-Powered Phishing Website Detection System</p>',
    unsafe_allow_html=True
)

st.divider()

st.markdown("### 🔍 Website Security Scanner")

st.write(
    "Enter a website URL below to analyze whether it is "
    "legitimate or potentially malicious."
)

# URL input
url = st.text_input(
    "Website URL",
    placeholder="https://example.com"
)

# Scan button
if st.button("🔎 Scan Website", use_container_width=True):

    if not url.strip():
        st.warning("Please enter a website URL.")

    else:
        try:
            with st.spinner("Analyzing website..."):
                result = predict_url(url)

            if result["fallback_count"] > 0:
                st.warning(
                   f'{result["fallback_count"]} features used fallback values. '
                   'Interpret this prediction cautiously.'
             )    
            if result["fallback_count"] > 0:
                   with st.expander("View unavailable features"):
                       for feature in result["fallback_features"]:
                             st.write("•", feature)
                             
            st.divider()
            st.subheader("Scan Results")

            if result["prediction"] == "Phishing":

                st.error("⚠️ Potential Phishing Website Detected")

                st.metric(
                    "Phishing Probability",
                    f'{result["probability"]}%'
                )

                st.warning(
                    "Avoid entering passwords, financial details "
                    "or other sensitive information."
                )

            else:

                st.success("✅ Website Classified as Legitimate")

                st.metric(
                    "Phishing Probability",
                    f'{result["probability"]}%'
                )
                
                # SHAP Explainability
                st.divider()
                st.subheader("🔍 AI Explainability")
                st.write("Top features influencing this prediction:")

                for item in result["top_features"]:

                   feature = item["feature"]
                   impact = item["impact"]

                   col1, col2 = st.columns([3, 1])

                   with col1:
                       st.write(feature)

                   with col2:
                       st.write(f"{impact:+.4f}")

                   st.progress(
                       min(abs(impact) / 5, 1.0)
                   )

                   if impact > 0:
                        st.caption("Pushes prediction toward phishing")
                   else:
                        st.caption("Pushes prediction away from phishing")

                st.info(
                    "No phishing classification was triggered. "
                    "This does not guarantee that the website is safe."
                )

        except Exception as e:
            st.error(f"An error occurred: {e}")

st.divider()

st.caption(
    "PhishGuard | Machine Learning-Based Phishing Detection"
)
st.caption(
    "Disclaimer: Predictions are model-based assessments, "
    "not guarantees of website safety."
)
