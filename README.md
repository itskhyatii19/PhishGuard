🛡️ PhishGuard — AI-Powered Phishing Website Detection
<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/XGBoost-Classifier-orange?logo=python&logoColor=white" alt="XGBoost">
  <img src="https://img.shields.io/badge/Streamlit-Web%20App-FF4B4B?logo=streamlit&logoColor=white" alt="Streamlit">
  <img src="https://img.shields.io/badge/SHAP-Explainable%20AI-8A2BE2" alt="SHAP">
  <img src="https://img.shields.io/badge/Status-Research%20Prototype-yellow" alt="Project status">
</p><p align="center">
  <b>Detect suspicious websites. Understand model predictions. Make safer browsing decisions.</b>
</p>PhishGuard is a machine-learning research prototype that classifies websites as potentially phishing or legitimate using website and URL characteristics. It uses an XGBoost classifier trained on the UCI Phishing Websites dataset and provides a Streamlit dashboard with phishing-probability estimates and SHAP-based explanations.
[!IMPORTANT]
PhishGuard is an academic prototype, not a production security product. Five live-input features currently use training-data-derived fallback values when external information is unavailable. The reported offline test metrics do not establish the accuracy of the live URL pipeline. A “Legitimate” result is not a guarantee that a website is safe.

✨ Features
- URL scanning: Enter a website URL through the Streamlit interface.
- Machine-learning classification: XGBoost predicts the phishing class.
- Phishing probability: Displays the model's estimated phishing probability.
- SHAP explainability: Shows the five strongest feature contributions for a prediction.
- Domain information: Uses WHOIS where available to retrieve domain age and registration information.
- Fallback transparency: Tracks unavailable features and warns when fallback values are used.
- Interactive dashboard: Presents scan results and explanations in a browser-based interface.
🧩 Problem Statement
Phishing websites imitate legitimate websites and services to trick visitors into revealing credentials, financial information, or other sensitive data. Users may not recognize suspicious URL structures or webpage characteristics, while manual website inspection is difficult to scale.

PhishGuard explores whether machine-learning classification of engineered website characteristics can help identify potentially phishing websites and make the model's decision factors easier to understand.
🎯 Objectives
- Explore and preprocess a public phishing-website dataset.
- Train and compare machine-learning classification algorithms.
- Develop an XGBoost model using 30 dataset features.
- Build a Python URL and webpage feature-extraction module.
- Connect the feature extractor to the trained model.
- Build an interactive Streamlit application.
- Add SHAP-based model explanations.
- Evaluate the model using classification metrics and a confusion matrix.
📊 Dataset
Source: UCI Machine Learning Repository — Phishing Websites
Dataset property	Value
Records	11,055
Columns	31
Input features	30
Target column	Result
Original legitimate label	1
Original phishing label	-1


The dataset contains pre-engineered characteristics relating to URLs, domains, webpage content, forms, redirects, DNS, traffic, and reputation indicators.
Target encoding
The original labels are converted for binary classification:
Original label	Model label	Meaning
1	0	Legitimate
-1	1	Phishing


Dataset note: The dataset contains engineered feature values rather than a collection of raw URLs. Training on it does not, by itself, provide a complete live URL feature-extraction system.
🧪 Feature Engineering
The primary model expects the following 30 features in the exact training order:
No.	Feature name
1	having_IP_Address
2	URL_Length
3	Shortining_Service
4	having_At_Symbol
5	double_slash_redirecting
6	Prefix_Suffix
7	having_Sub_Domain
8	SSLfinal_State
9	Domain_registeration_length
10	Favicon
11	port
12	HTTPS_token
13	Request_URL
14	URL_of_Anchor
15	Links_in_tags
16	SFH
17	Submitting_to_email
18	Abnormal_URL
19	Redirect
20	on_mouseover
21	RightClick
22	popUpWidnow
23	Iframe
24	age_of_domain
25	DNSRecord
26	web_traffic
27	Page_Rank
28	Google_Index
29	Links_pointing_to_page
30	Statistical_report


The dataset primarily uses categorical values such as -1, 0, and 1. Feature names, order, definitions, and encodings must remain consistent with the training data.
Feature extraction module
The extractor is located at:
src/url_feature_extractor.py
It includes URL parsing, IP detection, URL-length analysis, shortening-service detection, symbol and domain checks, HTTP/HTTPS and port inspection, webpage HTML inspection, anchor and resource analysis, form analysis, redirect inspection, DNS lookup, and WHOIS-based domain information.
Handling unavailable features
The following five features currently use fallback values derived from the training data when the live extractor cannot obtain them:
- web_traffic
- Page_Rank
- Google_Index
- Links_pointing_to_page
- Statistical_report
Occasional WHOIS or webpage retrieval failures may also result in fallback use. The application tracks unavailable features and displays a warning.
Fallback values are substitutes, not actual observations. Predictions made with fallback values must be treated as experimental. They should not be represented as fully validated real-world phishing assessments.

🤖 Model Development
Random Forest, Support Vector Machine (SVM), and XGBoost were explored during development. XGBoost was selected as the primary model.
Model property	Value
Algorithm	XGBoost Classifier
Input features	30
Saved model	models/phishguard_final.pkl
Fallback values	models/feature_fallbacks.pkl
Selected probability threshold	0.22


The prediction pipeline obtains the probability for model class 1 (Phishing) and applies the selected threshold:
- Probability ≥ 0.22 → Phishing
- Probability < 0.22 → Legitimate
The threshold was selected during model development. It should be re-evaluated using a fresh validation set before deployment.
📈 Model Evaluation
The reported 30-feature model results on the project test partition are:
Metric	Score
Accuracy	94.42%
Phishing precision	90.26%
Phishing recall	98.14%
Phishing F1-score	94.03%


Classification report
Class	Precision	Recall	F1-score	Support
Legitimate	0.98	0.91	0.95	1,258
Phishing	0.90	0.98	0.94	1,020
Accuracy			0.94	2,278
Macro average	0.94	0.95	0.94	2,278
Weighted average	0.95	0.94	0.94	2,278


Confusion matrix
Rows represent actual classes; columns represent predicted classes.
Actual / Predicted	Legitimate	Phishing
Legitimate	1,150	108
Phishing	19	1,001


Interpretation
- 1,150 legitimate samples were correctly classified.
- 1,001 phishing samples were correctly classified.
- 108 legitimate samples were incorrectly flagged as phishing.
- 19 phishing samples were incorrectly classified as legitimate.
The model achieved a phishing recall of 98.14% on this test partition.
[!NOTE]
The test partition had been used in earlier exploratory threshold comparisons before the final validation-selected threshold was evaluated. These figures should therefore be described as development results, not as a fully untouched independent benchmark. They measure the trained model on precomputed dataset features and do not establish equivalent performance for the live URL extraction pipeline.

🔍 SHAP Explainability
PhishGuard integrates SHAP (SHapley Additive exPlanations) to show which input features contributed most strongly to a model prediction.

The application displays:
- The five strongest feature contributions.
- SHAP contribution values.
- Whether a contribution pushes the explained prediction toward or away from phishing.
SHAP explanations describe how the model used its inputs. They do not prove that a feature caused a website to be malicious or safe. Explanations should also be interpreted cautiously when some inputs contain fallback values.
🖥️ Streamlit Application
The web interface is implemented in app.py.
Application capabilities
- Website URL input.
- Scan button and progress indicator.
- Phishing or legitimate classification.
- Phishing-probability display.
- Security messaging for potentially phishing websites.
- SHAP feature-contribution display.
- Warning when fallback values are used.
- Expandable list of unavailable features.
Application workflow
User enters URL
      |
      v
Streamlit Interface
      |
      v
URL / Webpage Feature Extraction
      |
      v
Handle Unavailable Features
      |
      v
Arrange 30 Features in Training Order
      |
      v
XGBoost Prediction
      |
      +----------------------+
      |                      |
      v                      v
Phishing Probability    SHAP Explanation
      |                      |
      +-----------+----------+
                  |
                  v
          Display Scan Results
🛠️ Technology Stack
<p>
  <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/XGBoost-FF6600?style=for-the-badge&logo=xgboost&logoColor=white" alt="XGBoost">
  <img src="https://img.shields.io/badge/Scikit--learn-F7931E?style=for-the-badge&logo=scikitlearn&logoColor=white" alt="Scikit-learn">
  <img src="https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" alt="Streamlit">
  <img src="https://img.shields.io/badge/SHAP-8A2BE2?style=for-the-badge" alt="SHAP">
  <img src="https://img.shields.io/badge/Pandas-150458?style=for-the-badge&logo=pandas&logoColor=white" alt="Pandas">
  <img src="https://img.shields.io/badge/NumPy-013243?style=for-the-badge&logo=numpy&logoColor=white" alt="NumPy">
  <img src="https://img.shields.io/badge/Git-F05032?style=for-the-badge&logo=git&logoColor=white" alt="Git">
  <img src="https://img.shields.io/badge/GitHub-181717?style=for-the-badge&logo=github&logoColor=white" alt="GitHub">
</p>Category	Tools
Programming	Python
Machine learning	XGBoost, Scikit-learn
Data processing	Pandas, NumPy
Explainable AI	SHAP
Web application	Streamlit
URL processing	urllib, ipaddress, re, tldextract
HTML parsing	BeautifulSoup
HTTP requests	Requests
Domain information	Python-WHOIS
Model persistence	Joblib
Development	Jupyter Notebook, VS Code
Version control	Git, GitHub


📁 Project Structure
PhishGuard/
│
├── data/
│   └── raw/
│       └── phishing_websites.arff
│
├── models/
│   ├── phishguard_final.pkl
│   ├── feature_fallbacks.pkl
│   └── phishguard_threshold.pkl
│
├── notebooks/
│   ├── 04_Model_Training.ipynb
│   ├── 08_Final_Model_Selection.ipynb
│   └── other_experiment_notebooks.ipynb
│
├── src/
│   └── url_feature_extractor.py
│
├── predict.py
├── app.py
├── architecture.md
├── requirements.txt
└── README.md
Update this tree to match the files actually committed to the repository. In particular, include phishguard_threshold.pkl only if that artifact exists in your project.
⚙️ Installation and Setup
1. Clone the repository
git clone <YOUR_REPOSITORY_URL>
cd PhishGuard
2. Create a virtual environment
Windows
python -m venv .venv
.venv\Scripts\activate
macOS / Linux
python3 -m venv .venv
source .venv/bin/activate
3. Install dependencies
pip install -r requirements.txt
If requirements.txt is not yet available, install the packages directly:
pip install pandas numpy scikit-learn xgboost
pip install streamlit shap joblib
pip install requests beautifulsoup4 python-whois
pip install tldextract scipy matplotlib seaborn
4. Verify required files
Ensure the following files are available:
models/phishguard_final.pkl
models/feature_fallbacks.pkl
src/url_feature_extractor.py
predict.py
app.py
5. Run the prediction script
python predict.py
6. Launch the Streamlit application
python -m streamlit run app.py
Open the local address shown in the terminal, normally:
http://localhost:8501
🧭 Current Project Status
Component	Status
Dataset exploration and preprocessing	Completed
Model comparison and training	Completed
30-feature XGBoost model	Completed
Model saving and loading	Completed
URL feature extraction module	Implemented; requires further validation
WHOIS domain information	Implemented
Prediction pipeline	Implemented
Fallback-value handling	Implemented
Streamlit interface	Implemented
SHAP explainability	Implemented
Live pipeline validation	Further testing required
README and architecture documentation	In progress
GitHub final cleanup	Pending


🚀 Future Scope
- Integrate reliable domain reputation and threat-intelligence sources.
- Improve extraction of all 30 features.
- Reduce dependence on training-data fallback values.
- Evaluate the live pipeline on a fresh, independently labelled URL dataset.
- Improve risk communication and SHAP visualizations.
- Add scan history and downloadable reports.
- Introduce robust logging and error handling.
- Add safe network-fetching controls.
- Monitor model drift and retrain using newer labelled data.
⚠️ Limitations and Responsible Use
PhishGuard is an academic research prototype developed for educational and demonstration purposes.
- Some model inputs are currently populated using fallback values.
- WHOIS, DNS, and webpage requests can fail because of network restrictions or unavailable records.
- The offline test metrics do not represent validated live-URL performance.
- Current phishing campaigns may differ from the examples in the training dataset.
- A legitimate classification does not guarantee website safety.
- A phishing classification is a model assessment, not definitive proof of malicious activity.
Do not use PhishGuard as a replacement for browser security warnings, antivirus software, or professional security review.

Any future webpage-fetching functionality should implement strict timeouts, redirect limits, network restrictions, and protections against server-side request forgery (SSRF).
🙏 Acknowledgements
- Dataset: UCI Machine Learning Repository — Phishing Websites
- XGBoost: Machine-learning classification.
- Scikit-learn: Model evaluation and preprocessing.
- SHAP: Explainable AI.
- Streamlit: Interactive web application.
- Python open-source ecosystem: Data processing, URL analysis, and webpage inspection.
Please follow the dataset's attribution and usage terms when redistributing it.
👩‍💻 Author
Khyati Sharma
B.Tech — Artificial Intelligence
Shoolini University
Academic Year: 2026–27

Project: PhishGuard — AI-Powered Phishing Website Detection
<p align="center">
  <b>Built with Python, Machine Learning, and Explainable AI. 🛡️</b>
</p>