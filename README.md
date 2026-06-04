# 📦 SynergyDash Pulse

> **Turn Complex Data Into Executive-Level Clarity**

SynergyDash Pulse is a professional, AI-driven business intelligence workspace built with Python and Streamlit. Powered by Google's Gemini models, the dashboard processes unstructured or raw client datasets, automatically routes them via specialized structural analytics engines (Sales, Marketing, or HR), and generates context-aware strategic briefings alongside premium interactive visualization pipelines.

---

## 🚀 Quickstart: Installation & Run Guide

Follow these steps to configure your local architecture and initialize the executive workspace.

### 📋 Prerequisites
* **Python 3.9+** installed on your terminal.
* A valid **Google Gemini API Key** (obtainable via [Google AI Studio](https://aistudio.google.com/)).

### Step 1: Clone the Workspace Repository
Clone this repository to your local path and navigate inside the workspace root:
```bash
git clone [https://github.com/YOUR_USERNAME/SynergyDash-Pulse.git](https://github.com/YOUR_USERNAME/SynergyDash-Pulse.git)
cd SynergyDash-Pulse


Step 2: Establish an Isolated Virtual Environment
It is highly recommended to isolate your dependencies using a virtual sandbox to prevent system-wide package version conflicts:

# Create the virtual environment
python -m venv .venv

# Activate the sandbox workspace (Windows)
.venv\Scripts\activate

# Activate the sandbox workspace (Mac/Linux)
source .venv/bin/activate


Step 3: Install Frozen Environment Dependencies
Ingest the exact frozen requirement distributions from the project ledger to ensure stable runtime builds:
pip install -r requirements.txt

Step 4: Inject API Secret Configuration
Streamlit utilizes a localized, native configuration framework to handle sensitive environment credentials seamlessly.

Create a hidden directory named .streamlit in the project root folder.

Inside that directory, create a configuration text file named secrets.toml.

Paste your Gemini API key inside using the exact structural design below:

# .streamlit/secrets.toml
GEMINI_API_KEY = "your_actual_gemini_api_key_here"


Step 5: Execute the Workspace Application
Spin up the local Streamlit compilation server. The interactive dashboard will automatically initialize inside your default web browser:
python -m streamlit run app.py


