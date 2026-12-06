import sys
import shap
from pathlib import Path

sys.path.append(str(Path(__file__).parent / "src"))
import joblib
import pandas as pd

# Load trained model and fallback values
model = joblib.load("models/phishguard_final.pkl")
fallback_values = joblib.load("models/feature_fallbacks.pkl")

def predict_url(url):

    from url_feature_extractor import extract_url_features

    features = extract_url_features(url)
    # Track unavailable features
    fallback_used = [
       key for key, value in features.items()
       if value is None
   ]
    
    # Replace unavailable values
    for key, value in features.items():
        if value is None:
            features[key] = fallback_values[key]

    # Arrange features in exact training order
    input_df = pd.DataFrame([features])

    input_df = input_df[list(fallback_values.keys())]
    # SHAP explainability
    explainer = shap.TreeExplainer(model)
    shap_values = explainer.shap_values(input_df)

    # Handle binary classification output
    if isinstance(shap_values, list):
       contributions = shap_values[1][0]
    else:
       contributions = shap_values[0]

    feature_importance = sorted(
       zip(input_df.columns, contributions),
       key=lambda x: abs(x[1]),
       reverse=True
    )

    top_features = [
       {
          "feature": name,
          "impact": round(float(value), 4)
       }
    for name, value in feature_importance[:5]
   ]
    
    # Predict phishing probability
    phishing_probability = model.predict_proba(input_df)[
    0, list(model.classes_).index(1)
    ]

    # Apply optimized threshold
    prediction = 1 if phishing_probability >= 0.22 else 0
   
    return {
        "prediction": "Phishing" if prediction == 1 else "Legitimate",
        "probability": round(float(phishing_probability) * 100, 2),
        "top_features": top_features,
        "fallback_count": len(fallback_used),
        "fallback_features": fallback_used
    }



# Test
#if __name__ == "__main__":
#    result = predict_url("https://www.google.com")
#    print(result)

if __name__ == "__main__":

    test_urls = [
        "https://www.google.com",
        "https://github.com",
        "https://www.wikipedia.org",
        "https://www.microsoft.com",
        "https://www.digilocker.gov.in"
    ]

    for url in test_urls:

        print("\nTesting:", url)

        try:
            result = predict_url(url)

            print("Prediction:", result["prediction"])
            print("Phishing Probability:", result["probability"], "%")
            print("Fallback Features:", result["fallback_count"])

        except Exception as e:
            print("Error:", e)
