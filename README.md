# AI Automation Analysis System

## 1. Project Overview

The AI Automation Analysis System is a Python-based application that uses Google's Gemini AI model and LangChain to evaluate the feasibility of automating different tasks using Artificial Intelligence and Quantum Computing.

The application generates structured analytical reports, evaluates potential advantages and disadvantages, identifies risks, recommends mitigation strategies, and validates specific requirements in the generated outputs.

It provides both an interactive command-line menu (`main.py`), standalone task scripts (`run_task1.py`, `run_task2.py`, `run_task3.py`), and a Streamlit web interface (`streamlit_app.py`) through which users can execute three different analysis tasks.

## 2. Problem Statement

Organizations increasingly use Artificial Intelligence to automate business operations and decision-making. However, the suitability of automation depends on the criticality of the task.

Automating a routine business operation is different from automating a medical decision that could affect human life.

This project evaluates automation feasibility across different criticality levels and examines whether Quantum Computing can provide practical alternatives to conventional AI.

## 3. Project Objectives

- Analyze the feasibility of AI automation in medium-criticality e-commerce operations.
- Evaluate the benefits and risks of AI in high-criticality medical applications.
- Compare Artificial Intelligence and Quantum Computing.
- Generate structured reports using Google's Gemini AI.
- Validate generated reports against predefined requirements.
- Benchmark execution latency and token usage across runs.
- Save generated reports automatically and safely for future reference.

## 4. Key Features

- Interactive command-line menu (`main.py`) and individual task runners (`run_task1.py`–`run_task3.py`).
- Streamlit dashboard (`streamlit_app.py`) with task navigation, structural validation results, available token-usage details, saved-report status, and UTF-8 `.txt` download.
- Google Gemini integration using the model name `gemini-3.5-flash-lite`.
- LangChain-based prompt management and execution.
- Separate prompts for individual analysis tasks.
- UTF-8 report generation with a 1 MiB encoded-size limit before validation, saving, or display.
- Structural output validation for required numbered sections and comparison tables.
- Report saving in the intended project `reports/` directory, with sanitized timestamp-based names and exclusive file creation.
- A benchmark helper (`modules/benchmark.py`) for measuring request latency and available input, output, and total token counts.
- Safe configuration and provider error handling through `ConfigurationError` and `GeminiClientError`.
- Modular and reusable Python architecture.

## 5. Tasks Implemented

### Task 1: E-commerce AI Automation

**Criticality Level:** Medium

Evaluates the feasibility of using AI to automate e-commerce operations.

The analysis includes:
- Feasibility of AI automation.
- Exactly five advantages.
- Exactly five disadvantages.
- Potential risks.
- Risk mitigation strategies.
- Final recommendations for autonomous and human-supervised operations.

### Task 2: Medical AI Automation

**Criticality Level:** High

Evaluates the safety and feasibility of using AI in medical applications.

The analysis includes:
- Feasibility of AI in medical environments.
- Exactly five advantages.
- Exactly five disadvantages.
- Major patient safety and operational risks.
- Risk mitigation strategies.
- Human supervision and clinical responsibility.
- Final recommendations.

### Task 3: AI vs Quantum Computing

Evaluates quantum computing's potential role in low-, medium-, and high-criticality task automation, and compares it with conventional AI.

The analysis includes:
- An introduction to AI and quantum computing.
- Low-criticality task automation.
- Medium-criticality task automation.
- High-criticality task automation.
- A comparison table with five requested dimensions: working principle, computational approach, maturity and availability, applications, and limitations.
- A conclusion distinguishing quantum-assisted computation from AI automation and describing current technology limitations.

## 6. Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.11–3.14 | Application runtime versions configured in CI |
| `langchain-core` 1.8.5 | Prompt templates and model-chain composition |
| `langchain-google-genai` 4.5.3 | Gemini chat-model integration |
| `python-dotenv` 1.2.4 | Loading the local `.env` file |
| Streamlit 1.67.0 | Web interface |
| Pillow 13.0.0 | Declared project dependency |
| Python standard library | File/path handling, validation, timing, and `unittest`-based tests |
| pytest, Ruff, pip-audit | Test, lint, and dependency-audit tools installed separately from `requirements.txt` |

Runtime package versions above are pinned in `requirements.txt`.

## 7. System Architecture

The application follows a modular architecture.

**Execution Flow:**

```mermaid
flowchart TD
    U[User] --> CLI[main.py CLI]
    U --> UI[Streamlit UI]
    CLI --> TS[run_task1.py / run_task2.py / run_task3.py]
    TS --> EX[execute_task]
    UI --> CFG[Task configuration]
    EX --> RUN[modules/task_runner.py: run_task]
    CFG --> RUN
    RUN --> INIT[initialize_model: load .env and create Gemini model]
    RUN --> PROMPT[Task prompt from prompts/]
    INIT --> CHAIN[LangChain prompt and model chain]
    PROMPT --> CHAIN
    CHAIN --> RESP[generate_response and extract_text]
    RESP --> SIZE[Check UTF-8 report size and encodability]
    SIZE -->|Within 1 MiB| SAVE[save_report]
    SAVE --> VALIDATE[Task-specific structural validation]
    VALIDATE --> RESULT[TaskResult]
    SIZE -->|Too large or unencodable| ERROR[Safe failure TaskResult]
    RESULT --> OUT[CLI display or Streamlit rendering and download]
    ERROR --> OUT
```

### Main Modules

- `main.py`: Displays the interactive menu and manages task selection.
- `run_task1.py`, `run_task2.py`, `run_task3.py`: Standalone CLI entry points and `TASK_CONFIG` definitions for each task.
- `streamlit_app.py`: Runs the task configurations and renders errors, reports, validation results, available usage metadata, and downloads.
- `modules/gemini_client.py`: Loads configuration, initializes Gemini, invokes the chain, classifies provider errors, and extracts readable text.
- `modules/task_runner.py`: Applies the response-size check and coordinates generation, saving, validation, and the `TaskResult`.
- `modules/output_validator.py`: Checks required report structure; it does not fact-check generated content.
- `modules/report_saver.py`: Validates the reports directory and writes reports exclusively with UTF-8 encoding.
- `modules/benchmark.py`: Provides a separate callable benchmark helper for latency and token metrics; it is not exposed as a CLI or Streamlit action.
- `prompts/`: Contains individual prompt templates for each task.

## 8. Project Structure

```text
AI-Automation-Analysis-System/
|-- .github/
|   `-- workflows/
|       `-- ci.yml
|-- .streamlit/
|   `-- config.toml
|-- prompts/
|   |-- ecommerce_prompt.py
|   |-- medical_prompt.py
|   `-- quantum_prompt.py
|-- modules/
|   |-- __init__.py
|   |-- benchmark.py
|   |-- gemini_client.py
|   |-- output_validator.py
|   |-- report_saver.py
|   `-- task_runner.py
|-- tests/
|   |-- __init__.py
|   |-- test_benchmark.py
|   |-- test_gemini_client.py
|   |-- test_main.py
|   |-- test_output_validator.py
|   |-- test_report_saver.py
|   |-- test_streamlit_app.py
|   `-- test_task_runner.py
|-- reports/                 # created for generated reports; ignored by Git
|-- main.py
|-- run_task1.py
|-- run_task2.py
|-- run_task3.py
|-- streamlit_app.py
|-- requirements.txt
|-- .env.example
|-- .gitignore
`-- README.md
```

The local `.env` file is intentionally not listed. Create it from `.env.example`; it is ignored by Git. Local virtual environments, caches, and generated reports are also excluded.

## 9. Installation and Setup

### Prerequisites

- Python 3.11 or later (Python 3.11–3.14 are configured in CI).
- Git.
- Internet connection.
- Google Gemini API key.

### Step 1: Clone the Repository

Open PowerShell and run:

```powershell
git clone https://github.com/varshinipotnuru24/AI-Automation-Analysis-System.git
Set-Location AI-Automation-Analysis-System
```

### Step 2: Create a Virtual Environment

```powershell
py -m venv .venv
```

Activate it:

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 3: Install Dependencies

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### Step 4: Configure the API Key

Create a local `.env` file from the safe template, then open it in a text editor:

```powershell
Copy-Item .env.example .env
notepad .env
```

Replace the placeholder locally with your own Gemini API key:

```env
GOOGLE_API_KEY=your_gemini_api_key_here
```

Do not share or commit `.env` or an API key. The application loads this file from the project root and does not override an already-set `GOOGLE_API_KEY` environment variable.

### Step 5: Run the Application

From the project root, start the interactive CLI:

```powershell
python main.py
```

The menu offers E-commerce, Medical, AI vs Quantum Computing, and Exit options. Individual task entry points are also available:

```powershell
python run_task1.py
python run_task2.py
python run_task3.py
```

### Streamlit Web Application

With the virtual environment activated and dependencies installed, launch the dashboard from the project root:

```powershell
streamlit run streamlit_app.py
```

The dashboard offers task selection, a Run analysis action, structural checks, available token metadata, saved-report status, and a UTF-8 text download. It uses the same task runner and does not ask users to enter credentials in the UI.

## 10. Application Usage

After executing `main.py`, an interactive menu appears.

```text
AI AUTOMATION FEASIBILITY ANALYSIS SYSTEM

1. E-commerce AI Automation (Medium Criticality)
2. Medical AI Automation (High Criticality)
3. AI vs Quantum Computing Analysis
4. Exit
```

Enter the corresponding number to execute a task.

The application requests a report from Gemini and displays the report, structural validation results, and available token-usage metadata.

Generated reports are written under the project `reports/` directory with timestamp-based filenames. The directory is created when needed and is ignored by Git.

## 11. Report Generation, Validation, and Saving

The CLI and Streamlit interface use the shared task runner:

1. The Gemini client loads `GOOGLE_API_KEY` from the process environment or the project-root `.env` file, then initializes the configured model.
2. The selected task prompt is composed with the model and invoked through LangChain.
3. The response is converted to text and checked for UTF-8 encodability and a maximum size of **1 MiB (1,048,576 bytes)**.
4. An unencodable or oversized response returns a safe failure result. It is not saved, validated, or rendered.
5. For a response within the limit, the saver attempts to write the report; structural validation then runs.
6. The CLI or Streamlit displays the report and validation outcomes. Streamlit also offers a UTF-8 text download.

A report-save failure does not discard successfully generated text: if validation completes, the task result remains successful with no report path, and the report can still be displayed or downloaded. Task success and validation pass/fail are separate outcomes.

### Structural Validation

`modules/output_validator.py` checks structure, not truth or safety:

- Tasks 1 and 2: the Advantages and Disadvantages sections each contain exactly five sequentially numbered items with non-empty bold titles.
- Task 3: the Quantum Computing Comparison section contains one non-empty header and exactly five non-empty data rows with a consistent number of columns.

These checks do not establish factual accuracy, clinical safety, or whether the analysis is appropriate for a specific decision.

## 12. Security and Error Handling

- **API-key handling:** The key is read from `GOOGLE_API_KEY`; `.env` and `.streamlit/secrets.toml` are ignored by Git. The client does not log the key, and dotenv loading does not override an existing environment variable.
- **Safe provider errors:** Authentication, permission, quota, timeout, and service failures are mapped to friendly messages. Unknown provider failures use a generic message; raw provider exception text is not included in the normal user-facing error path.
- **Configuration failures:** Missing or unreadable configuration is returned as a configuration error without exposing file contents.
- **Request settings:** Gemini is configured with five retries and a 120-second request timeout.
- **Response-size guard:** Extracted report text is measured as UTF-8 and limited to 1 MiB before saving, validation, or rendering. Oversized responses are rejected, not truncated.
- **Report-directory protection:** The saver strictly resolves the reports directory and requires it to match the intended project `reports/` path. Redirected symlinks or junctions, including in-project sibling targets, are rejected.
- **Safe report writes:** Filenames are sanitized; files are created exclusively so an existing report is not overwritten. Writes use UTF-8, and failed writes attempt to remove a partial file.
- **Streamlit presentation:** Failed task results are shown as errors without rendering their report text. The Streamlit configuration disables detailed error display.

The directory check does not eliminate a concurrent local filesystem replacement between validation and file creation. The application is intended for local use and does not attempt handle-relative operations to close that race.

## 13. Automated Testing

The tests use `unittest` assertions and mocks, and are run with pytest. They cover CLI dispatch, task results and error handling, Gemini-client classifications, structural validation, report size boundaries, report saving and path safety, benchmarking, and Streamlit behavior. Provider calls are mocked; these are not live Gemini integration tests.

Install the test runner if it is not already available:

```powershell
python -m pip install pytest
```

Run the suite from the project root:

```powershell
python -m pytest -v
```

Symlink and junction tests are platform-specific. They may be skipped when the operating system or environment does not permit the relevant link type to be created. The Windows junction cases use `mklink /J`; the current GitHub Actions test matrix runs on Ubuntu, so those Windows-specific cases are not exercised there.

## 14. Code Quality

Install Ruff separately from the runtime requirements if needed:

```powershell
python -m pip install ruff
python -m ruff check .
```

## 15. Dependency Security Audit

Install `pip-audit` if needed, then audit the dependency tree resolved from `requirements.txt`:

```powershell
python -m pip install pip-audit
pip-audit -r requirements.txt
```

## 16. Continuous Integration

GitHub Actions runs Ruff and pytest on Ubuntu for Python 3.11, 3.12, 3.13, and 3.14 on pushes and pull requests. A separate Ubuntu job runs `pip-audit` against `requirements.txt`. The workflow does not currently have a Windows runner.

## 17. Current Limitations

- Validation is structural only; it does not verify factual accuracy or clinical safety. Medical output is not patient-specific advice and requires qualified human oversight.
- Gemini generation requires internet access and a valid API key. Latency, availability, and quota behavior depend on the provider.
- The 1 MiB check runs after the provider has returned and the response has been extracted. It limits downstream validation, saving, and rendering, but does not cap peak memory used to receive the provider response.
- Reports are stored locally. The application does not provide user authentication, encryption at rest, shared storage, or per-user quotas; it is not configured as a public multi-user service.
- Automated tests do not make real Gemini requests. Platform-specific symlink/junction tests can be skipped when unsupported; Windows junction behavior is not covered by the current Ubuntu-only CI workflow.

## 18. Future Enhancements

- PDF report generation.
- Report history and comparison.
- Additional factuality and safety evaluation.
- More automation feasibility analysis scenarios.
- Cross-platform CI coverage for Windows filesystem behavior.
- Authentication and access controls before any shared deployment.

## 19. Conclusion

The AI Automation Analysis System provides three prompt-driven analyses through a shared Gemini task runner, CLI, and Streamlit interface. It applies structural checks and local report protections while leaving factual assessment and high-stakes decisions to qualified human reviewers.
