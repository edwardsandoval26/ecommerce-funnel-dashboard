# E-Commerce Conversion Funnel — Data Analyst Business Case

**TL;DR:** This project implements a Streamlit dashboard for analyzing user drop-off and conversion rates across an e-commerce purchase funnel. It combines statistical hypothesis testing, logistic regression, and an AI-powered insight engine to translate quantitative evidence into actionable recommendations for a non-technical (CEO) audience.

*Note 1: this README was written to be LLM-readable as well, so it can be used as a faithful summary of the project's implementation and design rationale.*

*Note 2: for assesing the dashboard you will need credentials, with username 'edwardtest' and password 'edwardtest'.*

---

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [Repository Structure](#2-repository-structure)
3. [File Reference](#3-file-reference)
   - [Python Scripts](#python-scripts)
   - [Markdown Files](#markdown-files)
   - [Container Files](#container-files)
4. [Running the Dashboard with Docker](#4-running-the-dashboard-with-docker)
   - [Prerequisites](#prerequisites)
   - [Build & Start](#build--start)
   - [Accessing the Dashboard](#accessing-the-dashboard)
   - [Stopping the Container](#stopping-the-container)
5. [Analytical Thinking & Design Decisions](#5-analytical-thinking--design-decisions)

---

## 1. Project Overview

The company CEO noticed alarmingly low conversion rates, especially from new users. This project answers the question:

> **Is there something structurally wrong in the conversion funnel, and which user segments are most affected?**

The analysis covers three funnel transitions:

| Transition | Description |
|---|---|
| **Home → Search** | Did users who landed on the home page perform a search? |
| **Search → Payment** | Did users who searched click through to the payment page? |
| **Payment → Confirmation** | Did users who reached the payment page complete their purchase? |

The dashboard is the central deliverable — it exposes filters, distribution charts, statistical evidence, and an on-demand AI narrative layer for non-technical stakeholders.

---

## 2. Repository Structure

```
Business Case - Data Analyst/
│
├── data/                            # Raw CSV tables (not committed to version control)
│   ├── home_page_table.csv
│   ├── search_page_table.csv
│   ├── payment_page_table.csv
│   ├── payment_confirmation_table.csv
│   ├── user_table.csv
│   ├── transition_A.csv             # Intermediate: Home → Search
│   ├── transition_B.csv             # Intermediate: Search → Payment
│   ├── transition_C.csv             # Intermediate: Payment → Confirmation
│   └── transition_table.csv         # Master table consumed by the dashboard
│
├── plots/                           # Auto-generated feature importance charts
│
├── container/                       # Docker configuration
│   ├── Dockerfile
│   ├── compose.yml
│   ├── requirements.txt
│   └── .env                         # API keys (never commit to git)
│
├── dashboard.py                     # Main Streamlit dashboard
├── dashboard_utils.py               # Statistical helpers + LLM inference
├── create_transition_data.py        # One-time ETL: builds transition_table.csv
├── data_quality_dropoff_rates.py    # EDA: data quality checks + raw drop-off rates
├── funnel_advanced_analysis.py      # ML models (Random Forest, Gradient Boosting)
├── plot_feature_importance.py       # Generates and saves feature importance plots
│
├── problem_code_context.md          # Business context injected into the LLM prompt
├── final_request.md                 # Output format instructions for the LLM
└── README.md                        # This file
```

---

## 3. File Reference

### Python Scripts

#### `dashboard.py`
The main Streamlit application. It is the only file the container executes at startup.

Responsibilities:
- **Filters panel** — transition selector (`Home → Search`, `Search → Payment`, `Payment → Confirmation`) and a date-range picker with predefined time-window presets (Full dataset, First/Second/Last third).
- **Distribution bar charts** — side-by-side stacked bars comparing device (Mobile vs Desktop) and sex (Male vs Female) distributions between users who dropped off (`passed = 0`) and users who converted (`passed = 1`).
- **Statistical analysis panel** — Chi-Square / Fisher's Exact tests for device × outcome and sex × outcome associations; logistic regression with Odds Ratios, 95% CIs, and p-values.
- **Context accumulator** (`ctx_parts`) — each section appends a structured text description of the data currently visible; these are assembled into a single `llm_context` string stored in Streamlit's session state.
- **AI Analysis section** — an "AI Insights" button that passes the assembled context to `dashboard_utils.llm_inference()` and renders the Gemini response as markdown directly on the page.

---

#### `dashboard_utils.py`
A utility module imported by `dashboard.py`. Keeps statistical and AI logic out of the UI file.

| Function | Purpose |
|---|---|
| `perform_statistical_analysis(df, column)` | Builds a contingency table for `column × passed`. Automatically falls back to **Fisher's Exact Test** when any cell count ≤ 5; otherwise runs a **Chi-Square test**. Returns the test name, statistic, p-value, and a significance label. |
| `train_logistic_regression(df)` | One-hot encodes `device` and `sex`, adds a `days_since_min` time feature, fits a `statsmodels` Logit model, and returns per-predictor Odds Ratios with 95% CIs and p-values. |
| `llm_inference(context_dashboard)` | Reads `problem_code_context.md` (business background) and `final_request.md` (output format), concatenates them with the live dashboard context, and sends the assembled prompt to the **Google Gemini** API. Returns the model's markdown-formatted response. |

The Gemini API key is read from the `GEMINI_API_KEY` environment variable injected via the container's `.env` file.

---

#### `create_transition_data.py`
A **one-time ETL script** that must be run before the dashboard is used. It:

1. Loads the five raw page tables and the user metadata table.
2. For each funnel step, marks every user as `passed = 1` if their `user_id` appears in the next page's table, or `passed = 0` otherwise.
3. Merges user metadata (device, sex, date) onto each transition sub-table.
4. Labels each row with a human-readable `transition` string.
5. Concatenates all three sub-tables into a single `data/transition_table.csv`.

This file is the single source of truth consumed by the dashboard. Run it once:

```bash
python create_transition_data.py
```

---

#### Exploratory & Modeling Scripts (`data_quality_dropoff_rates.py`, `funnel_advanced_analysis.py`, `plot_feature_importance.py`)
Together, these three standalone scripts were used during the initial exploration phase to understand the underlying nature of the data before building the dashboard. `data_quality_dropoff_rates.py` validates data quality (checking for duplicate `user_id`s and missing values across all raw tables) and quantifies the funnel itself — computing the **cumulative reach percentage** of each stage relative to the initial 90,400 registered users, as well as the **step-over-step drop-off rate**, surfacing the most damaging transitions (e.g. `Search → Payment`: 86.7% drop-off). `funnel_advanced_analysis.py` then tests how **predictable** each transition is given the available variables (`device`, `sex`, and a derived temporal feature), training Random Forest and Gradient Boosting classifiers — with class-weighting and SMOTE strategies to handle class imbalance — and reporting accuracy, precision, recall, and full classification reports complemented by the plots of importance generated in `plot_feature_importance.py`. 

---

### Markdown Files

#### `problem_code_context.md`
The **business context document** injected at the beginning of every LLM prompt. It describes:
- The four-page e-commerce site structure (Home, Search, Payment, Confirmation).
- The CEO's business concern (low conversion from new users).
- The schema of the `transition_table.csv` the dashboard reads from.

This file allows the LLM to ground its response in the actual problem domain rather than responding generically about any dashboard.

---

#### `ending_request.md`
The **output format specification** appended at the end of every LLM prompt. It instructs the model to:
- Address a **non-technical CEO** audience (no jargon).
- Structure its response strictly into three sections: `## Executive Summary`, `## Detailed Insights`, `## Recommendations`.
- Use markdown formatting in the output.

Keeping the prompt structure in a separate file makes it easy to iterate on tone or format without touching any Python code.

---

### Container Files

#### `container/Dockerfile`
Defines a minimal `python:3.10-slim` image. It copies `requirements.txt`, installs all Python dependencies, and sets the default command to launch the Streamlit server on port `8501` bound to all interfaces (`0.0.0.0`).

#### `container/compose.yml`
Orchestrates the single `eda-container` service. Key settings:
- **`build: .`** — builds the image from the `Dockerfile` in the same `container/` directory.
- **`volumes: - ../:/app`** — mounts the entire project root into `/app` inside the container, so live edits to `.py` files are reflected without rebuilding the image.
- **`ports: - "8501:8501"`** — exposes the Streamlit port to the host machine.
- **`env_file: - .env`** — injects the `GEMINI_API_KEY` as an environment variable.

#### `container/requirements.txt`
Pins all Python dependencies:

```
pandas, numpy, matplotlib, seaborn
scikit-learn, imbalanced-learn
streamlit, plotly
statsmodels
google-genai==2.10.0
```

#### `container/.env`
Stores the `GEMINI_API_KEY`. **This file must never be committed to a public repository.** Add it to `.gitignore`.

---

## 4. Running the Dashboard with Docker

### Prerequisites

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) (or Docker Engine + Docker Compose plugin) installed and running.
- A valid `GEMINI_API_KEY` set inside `container/.env`.
- The file `data/transition_table.csv` must exist. If it does not, generate it first:
  ```bash
  python create_transition_data.py
  ```

### Build & Start

All commands are run from inside the `container/` directory:

```bash
# 1. Navigate to the container folder
cd "Business Case - Data Analyst/container"

# 2. Build the Docker image and start the service in detached mode
docker compose up --build -d
```

> **First run only:** Docker will download the `python:3.10-slim` base image and install all packages from `requirements.txt`. This takes ~2–3 minutes. Subsequent starts are near-instant.

### Accessing the Dashboard

Once the container is running, open your browser and navigate to:

```
http://localhost:8501
```

The Streamlit dashboard will load automatically.

### Stopping the Container

```bash
docker compose down
```

To also remove the built image (forces a full rebuild on the next start):

```bash
docker compose down --rmi local
```

---

## 5. Analytical Thinking & Design Decisions
### Why build a transition table instead of querying raw files?
The five raw page tables represent independent snapshots of which users visited each page — they do not explicitly record whether a user *failed* to advance. Building `transition_table.csv` via `create_transition_data.py` encodes the funnel logic once, producing a single tidy table where every row is a user-transition event with a binary `passed` outcome. This simplifies every downstream analysis to a straightforward filter rather than repeated multi-table joins.
### Why segment by device and sex?
The two demographic dimensions available in `user_table.csv` are `device` (Mobile / Desktop) and `sex` (Male / Female). Apart from `date`, these were the only unique attributes actually stored for each user, so they are the only levers available to segment and act on — e.g., by investing in mobile UX improvements or targeting a specific demographic with a campaign. Time (`date`) was included as a covariate to control for temporal trends.
### Why use statistical tests before machine learning, and why include logistic regression in the dashboard?
The dashboard deliberately leads with **hypothesis testing** (Chi-Square / Fisher's Exact) before presenting model coefficients. Statistical tests answer a binary question — *"Is this association real or noise?"* — with a universally understood p-value. Machine learning answers a different question: *"How much does each variable move the needle?"* Presenting both gives a complete picture: the test validates that a relationship exists; the Odds Ratio quantifies its practical size.

The Odds Ratio from a logistic regression model is the most interpretable effect-size metric for a binary outcome: *"Mobile users have 1.4× the odds of dropping off compared to Desktop users."* Including logistic regression alongside the hypothesis tests adds robustness to the statistical evidence of impact and provides an additional layer of interpretability. By also including the 95% CI and p-value, the dashboard communicates both the direction and the uncertainty of each estimate — essential for avoiding over-confident business decisions based on noisy data.
### Why add an AI layer?
Statistical outputs are precise but require data literacy to interpret. The AI Insights section bridges the gap between the quantitative evidence and the business audience. By injecting the **live dashboard state** (active filters, distribution breakdowns, test results, regression coefficients) as structured text into the LLM prompt alongside the business context (`problem_code_context.md`) and output format (`ending_request.md`), the model always generates a narrative that is:
- **Specific** to the currently visible data, not generic.
- **Structured** for a CEO reader (Executive Summary → Insights → Recommendations).
- **On-demand** — the LLM call is only made when the button is pressed, avoiding unnecessary API costs on every page load.
### Why keep the prompt components in separate `.md` files?
Separating `problem_code_context.md` (static business background) and `ending_request.md` (instructions tied to the last suggestions of the prompt passed to the LLM, i.e. the closing output-format guidance) from the Python code allows non-developers to iterate on tone, format, and framing without touching the application logic. `.md` is used specifically because Markdown is a well-known format with just enough structure to represent visual/organizational information through plain-text syntax (headers, lists, emphasis) — making it easy for an LLM to infer importance and hierarchy directly from raw text, while remaining just as easy for humans to read and visualize. The dynamic part — the dashboard state — is assembled in code and injected between them at runtime.
