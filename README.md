PhishGuard --- Phishing Website Detection Using Machine Learning
Project status: Core 30-feature machine-learning model trained;
URL feature extraction and end-user application integration are in
progress.

1. Overview
PhishGuard is an academic machine-learning project focused on
identifying potentially phishing websites using URL- and webpage-related
characteristics. The project uses the UCI Phishing Websites dataset
and an XGBoost classifier.

The trained model expects 30 engineered input features. A separate
nine-feature URL-only experiment was also conducted to investigate
direct URL prediction. That experiment achieved lower performance and is
retained as a baseline rather than the primary model.

Important status note: The 30-feature classifier has been trained
and saved. A complete, validated pipeline that accepts an arbitrary live
URL, extracts all 30 model features, and returns a prediction has not
yet been completed. Some features require webpage inspection or external
information and cannot reliably be derived from the URL string alone.
2. Problem Statement
Phishing websites imitate legitimate websites or services to deceive
visitors into revealing credentials, financial information, or other
sensitive data. Manual inspection is difficult to scale and users may
not recognize suspicious URL patterns or webpage characteristics.

PhishGuard investigates whether machine-learning classification of
website characteristics can help distinguish phishing websites from
legitimate websites.
3. Objectives
- Study and prepare a public phishing-website dataset.
- Explore the dataset and understand its feature representation.
- Train and evaluate machine-learning classifiers.
- Develop an XGBoost model using 30 dataset features.
- Investigate URL-only feature extraction as a practical input method.
- Work toward an application that can accept a URL and present a risk
  assessment.
- Document the model's measured performance and limitations honestly.
4. Dataset
Source: UCI Machine Learning Repository --- Phishing Websites
dataset.
- Number of records: 11,055
- Number of columns: 31
- Input features: 30
- Target column: Result
- Original target encoding: 1 = Legitimate, -1 = Phishing
- For phishing-positive binary classification: 1 = Phishing,
  0 = Legitimate
The dataset contains engineered characteristics related to URLs,
domains, webpage content, redirects, forms, scripts, DNS, traffic, and
external reputation indicators.

The dataset is not a collection of raw URLs. It contains precomputed
feature values. Therefore, training on this dataset does not by itself
create a complete live-URL feature extraction system.
Data preparation notes
The dataset was loaded from its ARFF file and converted into a pandas
DataFrame. The inspected dataset contained no missing values. A
duplicate analysis found 5,206 duplicate rows (approximately 47.09%).
There were 64 groups of identical feature combinations with conflicting
target labels. To reduce identical-feature leakage between partitions,
group-based splitting was used in the model experiments.
5. Features
The primary model uses the following 30 columns, in this order:
1. having_IP_Address
2. URL_Length
3. Shortining_Service
4. having_At_Symbol
5. double_slash_redirecting
6. Prefix_Suffix
7. having_Sub_Domain
8. SSLfinal_State
9. Domain_registeration_length
10. Favicon
11. port
12. HTTPS_token
13. Request_URL
14. URL_of_Anchor
15. Links_in_tags
16. SFH
17. Submitting_to_email
18. Abnormal_URL
19. Redirect
20. on_mouseover
21. RightClick
22. popUpWidnow
23. Iframe
24. age_of_domain
25. DNSRecord
26. web_traffic
27. Page_Rank
28. Google_Index
29. Links_pointing_to_page
30. Statistical_report
The model expects values consistent with the dataset's original
encoding. The feature order must be preserved at prediction time.
6. Model Development
Several classifiers were explored during development, including Random
Forest, SVM, and XGBoost. An XGBoost classifier was selected for the
main saved model.

The project also used a validation partition to select an operating
threshold for the saved 30-feature model. The saved artifact is named:
models/phishguard_final.pkl
The threshold artifact is:
models/phishguard_threshold.pkl
The model file was verified to load as an XGBClassifier and to expect
30 features.
Main model evaluation
The saved 30-feature model's reported evaluation on the test partition
was:

  Metric                 Result
  Accuracy               94.42%
Phishing precision     90.26%
Phishing recall        98.14%
Phishing F1-score      94.03%

Confusion matrix (class order: Legitimate, Phishing):

  Actual / Predicted     Legitimate   Phishing
  Legitimate                  1,150        108
Phishing                       19      1,001

Evaluation caveat: The test partition had been used for earlier
exploratory threshold comparisons before the final validation-selected
threshold was evaluated. Consequently, these figures should be treated
as development results rather than a fully untouched, independent final
benchmark. This caveat should be disclosed in presentations and reports.
7. URL-only experiment
A separate XGBoost experiment was trained using nine features that were
considered potentially derivable from a URL:
- having_IP_Address
- URL_Length
- Shortining_Service
- having_At_Symbol
- double_slash_redirecting
- Prefix_Suffix
- having_Sub_Domain
- port
- HTTPS_token
This experiment used a group-based train/validation/test split:

  Partition      Records
  Training         9,246
Validation         655
Testing          1,154

At a validation-selected threshold of 0.40, the test results were:

  Metric                 Result
  Accuracy               71.49%
Phishing precision     53.90%
Phishing recall        76.49%
Phishing F1-score      63.24%
ROC-AUC                78.82%

Confusion matrix (class order: Legitimate, Phishing):

  Actual / Predicted     Legitimate   Phishing
  Legitimate                    542        242
Phishing                       87        283

These results show that the nine-feature model is weaker than the
30-feature model. It is retained as an experiment and is not recommended
as the primary detector.
8. Feature Extraction and Application Status
An initial Python function was started to extract URL-level
characteristics. The first seven implemented heuristics cover IP
address, URL length, shortening service, @ symbol, double-slash
redirection pattern, domain hyphen, and subdomain count. Additional
feature work was started but is not yet complete or validated against
the UCI feature-generation definitions.

Several of the 30 features require more than the URL text:
- TLS/certificate and HTTP response inspection
- HTML and resource inspection
- Form and anchor analysis
- DNS and domain-registration information
- External traffic, ranking, indexing, and reputation sources
The current extractor is therefore a development component, not a
validated production feature pipeline. The model should not be used for
real-world decisions until the complete feature pipeline has been
implemented and evaluated on representative URLs.
9. Technology Stack
- Python
- pandas and NumPy
- scikit-learn
- XGBoost
- SciPy (ARFF dataset loading)
- joblib (model persistence)
- Matplotlib / Seaborn (exploratory analysis and plots)
- Jupyter Notebook
- tldextract (domain parsing experiment)
A Streamlit interface has been considered as a lightweight demonstration
interface, but it should be listed as implemented only after it has
actually been built and tested.
10. Repository Structure
The following is the intended/working project organization; filenames
may vary as development continues.
PhishGuard/
├── data/
│   └── raw/
│       └── phishing_websites.arff
├── models/
│   ├── phishguard_final.pkl
│   └── phishguard_threshold.pkl
├── notebooks/
│   ├── exploratory_analysis_and_model_training.ipynb
│   ├── 09_URL_Feature_Extraction.ipynb
│   └── 02_URL_Model_Finalization.ipynb
├── src/
│   └── url_feature_extractor.py
├── README.md
└── requirements.txt
This is a representative structure based on the project workflow. Update
it to match the actual repository before publishing.
11. Setup
Clone the repository
git clone <YOUR_REPOSITORY_URL>
cd PhishGuard
Create and activate a virtual environment
Windows:
python -m venv .venv
.venv\Scripts\activate
macOS / Linux:
python3 -m venv .venv
source .venv/bin/activate
Install dependencies
If a requirements.txt file is available:
pip install -r requirements.txt
Otherwise, install the core packages:
pip install pandas numpy scikit-learn xgboost scipy joblib matplotlib seaborn tldextract jupyter
12. Current Usage
The trained model can currently be loaded for notebook-based evaluation
when the model artifact and the correctly ordered 30-feature input
matrix are available:
import joblib

model = joblib.load("models/phishguard_final.pkl")
print(type(model).__name__)
print("Expected feature count:", model.n_features_in_)
Expected model type: XGBClassifier
Expected feature count: 30

A complete command-line or web application for arbitrary URL input is
not yet available. Do not pass a partially populated feature dictionary
to the model.
13. Limitations
- The training data contains engineered features rather than raw live
  URLs.
- The full 30-feature URL extraction pipeline is incomplete.
- Some features depend on webpage inspection or external data
  providers.
- The nine-feature URL-only experiment has limited test performance.
- The primary model's reported test partition was previously explored
  during threshold experimentation.
- Dataset performance does not guarantee performance on current,
  unseen phishing campaigns.
- A prediction should be treated as an indicator, not proof that a
  website is safe or malicious.
14. Future Scope
- Complete and validate extraction of all feasible features.
- Define safe handling for features that require external data or
  cannot be obtained.
- Evaluate on a fresh, time-separated dataset of real URLs.
- Build a Streamlit interface for URL submission and prediction.
- Add clear probability/risk communication and model explanations.
- Add robust error handling, logging, and safe network-fetching
  controls.
- Monitor model drift and retrain using newer, carefully labelled
  data.
15. Responsible Use
PhishGuard is an academic project and research prototype. It must not be
treated as a replacement for browser security warnings, security
software, or professional security review. Do not enter credentials into
suspicious websites to test them. Any future webpage-fetching component
should use strict timeouts, redirect limits, network restrictions, and
protections against server-side request forgery (SSRF).
16. Acknowledgement
Dataset: UCI Machine Learning Repository, Phishing Websites dataset.
Please retain the dataset's required attribution and follow its stated
terms of use when redistributing data.
Maintainer: Khyati Sharma
Institution: Shoolini University
Academic Year: 2026-27