# ☸️ KubeExplain AI

**An AI-powered Kubernetes configuration assistant that validates YAML manifests, identifies configuration issues, and explains how to fix them using Google Gemini.**

[![Live Demo](https://img.shields.io/badge/Live%20Demo-Streamlit-red?logo=streamlit)](https://kube-explain-ai.streamlit.app/)
[![Python](https://img.shields.io/badge/Python-3.12%2B-blue?logo=python)](https://www.python.org/)
[![Tests](https://img.shields.io/badge/Tests-20%20Passing-success)](https://github.com/harinirajm0han/kube-explain-ai)

## 🚀 Live Demo

**Try KubeExplain AI:** https://kube-explain-ai.streamlit.app/

Paste a Kubernetes YAML configuration, run validation, and request an AI-powered explanation of the findings.

## 📌 About the Project

Kubernetes configuration files can contain structural errors and configuration problems that are difficult for developers to identify and understand.

KubeExplain AI helps developers by combining Kubernetes validation with AI-powered explanations.

The application:
- Validates supported Kubernetes resources against Kubernetes schemas.
- Identifies configuration issues through custom validation rules.
- Categorizes findings by severity.
- Uses Google Gemini to explain validation findings in beginner-friendly language.
- Provides practical recommendations and corrected YAML examples where useful.

## ✨ Features

### 1. Kubernetes YAML Validation
- Analyzes Kubernetes YAML configurations.
- Supports Deployment and Service resources.
- Identifies missing or invalid configuration fields.

### 2. Kubernetes Schema Validation
- Uses `kubernetes-validate`.
- Checks supported resources against Kubernetes schemas.
- Reports schema errors with field paths and suggestions.

### 3. Custom Best-Practice Checks
- Checks Deployment replica configurations.
- Validates container image configuration.
- Checks resource requests and limits.
- Checks readiness and liveness probes.
- Validates Service selectors, ports, and protocols.

### 4. Gemini AI Explanations
- Explains what went wrong.
- Describes why an issue matters.
- Suggests practical fixes.
- Provides corrected YAML examples when useful.
- Distinguishes schema errors from best-practice recommendations.

### 5. Automated Testing and CI
- Unit tests using pytest.
- Automated GitHub Actions workflow.
- Tests for validation rules, edge cases, schema validation, and AI integration.

## 🏗️ Architecture

```text
              User
                |
                v
        Streamlit Interface
                |
                v
       Kubernetes YAML Input
                |
                v
       YAML Parsing (PyYAML)
                |
          +-----+------+
          |            |
          v            v
     Schema         Custom
    Validator      Validator
          |            |
          +-----+------+
                |
                v
        Validation Findings
                |
                v
          Gemini AI
                |
                v
       AI-Powered Explanation
                |
                v
        Results in Streamlit
```

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application development |
| Streamlit | Web interface |
| PyYAML | YAML parsing |
| kubernetes-validate | Kubernetes schema validation |
| Google Gemini API | AI-powered explanations |
| google-genai | Gemini Python SDK |
| pytest | Automated testing |
| Git & GitHub | Version control |
| GitHub Actions | Continuous integration |
| Streamlit Community Cloud | Application deployment |

## 📂 Project Structure

```text
kube-explain-ai/
│
├── app.py
├── validator.py
├── schema_validator.py
├── ai_explainer.py
│
├── test_validator.py
├── test_schema_validator.py
├── test_ai_explainer.py
│
├── requirements.txt
├── .gitignore
│
└── .github/
    └── workflows/
        └── tests.yml
```

## ⚙️ Run Locally

### Prerequisites

- Python 3.12 or later
- Git
- Google Gemini API key

### 1. Clone the repository

```bash
git clone https://github.com/harinirajm0han/kube-explain-ai.git
cd kube-explain-ai
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it:

**Windows**
```bash
.venv\Scripts\activate
```

**Linux/macOS**
```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure the Gemini API key

Set the `GEMINI_API_KEY` environment variable.

**Linux/macOS**
```bash
export GEMINI_API_KEY="your-api-key"
```

**Windows PowerShell**
```powershell
$env:GEMINI_API_KEY="your-api-key"
```

Never commit your API key to GitHub.

### 5. Run the application

```bash
streamlit run app.py
```

Open the local URL provided by Streamlit.

## 🧪 Run Tests

Execute the automated test suite:

```bash
pytest -v
```

The project currently includes **20 automated tests** covering:

- Custom Kubernetes validation.
- Kubernetes schema validation.
- Edge cases.
- AI explanation logic.
- API key and error handling.
- Mocked Gemini API responses.

## 🔄 CI/CD

GitHub Actions automatically runs the pytest suite when changes are pushed to supported branches or when pull requests target `main`.

This helps catch regressions before merging changes.

## 🔐 Security Notes

- Gemini API credentials are provided through environment variables or deployment secrets.
- API keys must never be committed to source control.
- Use synthetic or non-confidential Kubernetes manifests when testing with external AI services.
- AI-generated recommendations should be reviewed before applying changes to a cluster.

## 🎯 Future Enhancements

- Support for additional Kubernetes resource types.
- YAML auto-correction and downloadable corrected manifests.
- Docker-based deployment.
- Kubernetes cluster configuration analysis.
- More advanced security and resource optimization checks.
- Expanded test coverage.

## 👩‍💻 Author

**Harini Rajmohan**

Computer Science Engineer | Full Stack Developer | DevOps & AI Enthusiast

GitHub: https://github.com/harinirajm0han

---

⭐ If you find KubeExplain AI useful, consider starring the repository!