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
- Streamlit web dashboard (`streamlit_app.py`) with task cards, quality check badges, `.txt` report download, and a collapsed **Technical Details** expander.
- Google Gemini AI integration.
- LangChain-based prompt management and execution.
- Separate prompts for individual analysis tasks.
- Automated report generation.
- Output validation for required numbered sections and comparison tables.
- Performance benchmarking (`modules/benchmark.py`) tracking wall-clock latency (`time.perf_counter()`) and token counts (`input_tokens`, `output_tokens`, `total_tokens`, `cache_read`).
- Path-safe timestamp-based report filenames inside `reports/`.
- API error handling (`GeminiClientError`) and configuration validation (`ConfigurationError`).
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

Evaluates whether Quantum Computing can automate tasks with different criticality levels.

The analysis includes:
- Introduction to Artificial Intelligence.
- Introduction to Quantum Computing.
- Low-criticality task automation.
- Medium-criticality task automation.
- High-criticality task automation.
- Comparison of AI and Quantum Computing across exactly five dimensions.
- Final recommendations.

## 6. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application development |
| Streamlit | Interactive web interface and report inspection |
| Google Gemini | AI-powered report generation |
| LangChain | Prompt management and model execution |
| langchain-google-genai | Gemini integration with LangChain |
| python-dotenv | Secure environment variable management |
| unittest | Automated unit and edge-case testing |
| Regular Expressions | Output validation |
| pathlib & time.perf_counter | Path containment, file handling, and latency benchmarking |

## 7. System Architecture

The application follows a modular architecture.

**Execution Flow:**

```text
User -> main.py / run_task*.py / streamlit_app.py -> invoke_task / task selection
     -> modules/task_runner.py -> prompts/ -> LangChain prompt | Gemini model chain
     -> response extraction & token telemetry -> modules/output_validator.py
     -> path-safe save to reports/ -> displayed report, quality checks & metrics
```

### Main Modules

- `main.py`: Displays the interactive menu and manages task selection.
- `run_task1.py`, `run_task2.py`, `run_task3.py`: Standalone CLI entry points and `TASK_CONFIG` definitions for each task.
- `streamlit_app.py`: Streamlit web UI for running tasks, viewing validation checks, inspecting token telemetry and saved report filenames, and downloading reports.
- `modules/gemini_client.py`: Initializes Gemini (`initialize_model`), executes LangChain chains (`generate_response`), extracts readable text (`extract_text`), and raises `ConfigurationError` or `GeminiClientError`.
- `modules/task_runner.py`: Provides reusable execution logic (`run_task`) for CLI and UI callers.
- `modules/output_validator.py`: Checks whether generated outputs satisfy predefined formatting requirements.
- `modules/report_saver.py`: Enforces path containment inside `reports/` and saves reports with timestamp-based filenames.
- `modules/benchmark.py`: Measures per-run latency (`benchmark_prompt_task`), safely extracts token usage metrics, and computes aggregate summaries (`summarize_benchmark`).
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
|   |-- test_benchmark.py
|   |-- test_gemini_client.py
|   |-- test_output_validator.py
|   |-- test_report_saver.py
|   |-- test_streamlit_app.py
|   `-- test_task_runner.py
|-- reports/                 # generated reports (ignored by Git)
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

The local `.env` file is intentionally not listed: it holds a private API key and is ignored by Git.

## 9. Installation and Setup

### Prerequisites

- Python 3.11 or later.
- Visual Studio Code or another Python IDE.
- Internet connection.
- Google Gemini API key.

### Step 1: Clone the Repository

```bash
git clone https://github.com/varshinipotnuru24/AI-Automation-Analysis-System.git
```

Navigate into the project directory:

```bash
cd AI-Automation-Analysis-System
```

### Step 2: Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows PowerShell:

```powershell
venv\Scripts\Activate.ps1
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure the API Key

The repository provides `.env.example` as a safe template. Create your own local `.env` file from it:

```powershell
Copy-Item .env.example .env
```

Then add your own Gemini API key to `.env`:

```env
GOOGLE_API_KEY=your_gemini_api_key_here
```

Replace only the placeholder locally. **Never commit or upload `.env` or an API key to GitHub.**

### Step 5: Run the Application

Interactive CLI menu:

```bash
python main.py
```

Or run individual tasks directly:

```powershell
python run_task1.py
python run_task2.py
python run_task3.py
```

### Streamlit Web Application

The project also includes a Streamlit dashboard that reuses the existing
Gemini, validation, and report-saving pipeline.

Activate the virtual environment on Windows PowerShell:

```powershell
venv\Scripts\Activate.ps1
```

Install the project dependencies (including Streamlit):

```powershell
pip install -r requirements.txt
```

Launch the web application from the project root:

```powershell
streamlit run streamlit_app.py
```

The dashboard preserves the latest generated report during normal Streamlit
reruns, displays structural validation checks, surfaces token metrics and the
saved report filename inside a collapsed **Technical Details** expander, and
provides a UTF-8 text download button. Gemini credentials continue to be loaded
from the existing environment configuration; do not enter or expose API keys in
the interface.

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

The application generates the analysis using Gemini, validates structure, and displays the results.

Generated reports are stored in the `reports/` directory with unique timestamps.

## 11. Output Validation

The application includes an output validation module to check whether the generated reports meet predefined structural requirements.

Validation includes:

- Task 1: Exactly five correctly numbered advantages and disadvantages.
- Task 2: Exactly five correctly numbered advantages and disadvantages.
- Task 3: Exactly five comparison dimensions in the comparison table.

Validation results are displayed as PASS or FAIL.

This helps identify missing or incorrectly formatted sections in AI-generated responses. It does not independently verify the factual accuracy of the generated analysis.

## 12. Error Handling and Security

The application incorporates several basic security and reliability practices:

- API keys are stored in environment variables (`GOOGLE_API_KEY`).
- The `.env` and `.streamlit/secrets.toml` files are excluded through `.gitignore`.
- Missing API keys are detected during initialization (`ConfigurationError`).
- API errors are classified and displayed with appropriate messages (`GeminiClientError`) without exposing secrets or raw tracebacks.
- Gemini uses five configured retries and a 120-second request timeout.
- Path containment checks in `modules/report_saver.py` prevent directory traversal outside `reports/`.
- Report writes reject a `reports/` directory redirected outside the project and create files exclusively to avoid overwriting existing files.
- Generated reports use UTF-8 encoding and timestamp-based filenames to reduce accidental report overwriting.

## Automated Testing

Automated tests help keep the application reliable as it changes. The suite uses Python's built-in `unittest` framework together with mocks and temporary directories.

Run the test suite from the project root:

```bash
python -m pytest -q
```

The tests cover benchmarking, Gemini client behavior, output validation, report saving and path safety, task execution, and Streamlit navigation/error presentation. Gemini calls are mocked; tests do not require a real API key or consume API credits. The suite can also be run with `python -m unittest discover -s tests -t . -v`.

Run Ruff locally with `ruff check .`.

## Continuous Integration

GitHub Actions runs Ruff and pytest on Python 3.11, 3.12, 3.13, and 3.14 for pushes and pull requests. A separate job runs `pip-audit` against the dependency tree resolved from `requirements.txt`; the audit fails if it finds known vulnerabilities.

## Known Limitations

- Output validation checks report structure only; it does not verify factual accuracy or clinical safety. Medical content requires qualified human review and is not patient-specific advice.
- Gemini generation requires internet access and a valid API key. Latency and availability depend on Google’s service, network conditions, quotas, and retry behavior.
- Reports are stored locally under `reports/`; this application does not provide shared storage, authentication, or per-user usage limits. Use suitable access controls and quotas before making a deployment public.
- The project has no live Gemini integration tests, to avoid sending project prompts or incurring API charges during automated checks.

## 13. Future Enhancements

- PDF report generation.
- Report history and comparison.
- Advanced factual accuracy evaluation.
- More automation feasibility analysis scenarios.
- Visualization of AI-generated risk assessments.
- Database integration for report management.

## 14. Conclusion

The AI Automation Analysis System demonstrates how Large Language Models can be integrated into a modular Python application to perform structured feasibility analysis.

By evaluating e-commerce, medical, and quantum computing scenarios, the project highlights the importance of balancing automation capabilities with reliability, safety, and human supervision.

The system demonstrates practical implementation of Python, LangChain, Streamlit, Gemini API integration, prompt engineering, automated validation, benchmarking, and report generation.