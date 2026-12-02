# AI Automation Analysis System

## 1. Project Overview

The AI Automation Analysis System is a Python-based application that uses Google's Gemini AI model and LangChain to evaluate the feasibility of automating different tasks using Artificial Intelligence and Quantum Computing.

The application generates structured analytical reports, evaluates potential advantages and disadvantages, identifies risks, recommends mitigation strategies, and validates specific requirements in the generated outputs.

It provides an interactive menu through which users can execute three different analysis tasks.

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
- Save generated reports automatically for future reference.

## 4. Key Features

- Interactive command-line menu.
- Google Gemini AI integration.
- LangChain-based prompt management and execution.
- Separate prompts for individual analysis tasks.
- Automated report generation.
- Output validation for required numbered sections.
- Timestamp-based report filenames.
- Token usage information.
- API error handling and configuration validation.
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
| Google Gemini | AI-powered report generation |
| LangChain | Prompt management and model execution |
| langchain-google-genai | Gemini integration with LangChain |
| python-dotenv | Secure environment variable management |
| Regular Expressions | Output validation |
| pathlib | File and directory management |

## 7. System Architecture

The application follows a modular architecture.

**Execution Flow:**

User  
↓  
Main Menu (`main.py`)  
↓  
Task Selection  
↓  
Task Runner (`modules/task_runner.py`)  
↓  
Prompt Templates (`prompts/`)  
↓  
LangChain Processing Chain  
↓  
Google Gemini AI  
↓  
Response Extraction  
↓  
Report Saving (`modules/report_saver.py`)  
↓  
Output Validation (`modules/output_validator.py`)  
↓  
Final Report and Token Usage

### Main Modules

- `main.py`: Displays the menu and manages task selection.
- `modules/gemini_client.py`: Initializes Gemini, executes LangChain chains, handles API errors, and extracts response text.
- `modules/task_runner.py`: Provides reusable execution logic for all three tasks.
- `modules/output_validator.py`: Checks whether generated outputs satisfy predefined formatting requirements.
- `modules/report_saver.py`: Saves generated reports with timestamp-based filenames.
- `prompts/`: Contains individual prompt templates for each task.

## 8. Project Structure

```text
sethu_ai/
│
├── prompts/
│   ├── __init__.py
│   ├── ecommerce_prompt.py
│   ├── medical_prompt.py
│   └── quantum_prompt.py
│
├── modules/
│   ├── __init__.py
│   ├── gemini_client.py
│   ├── output_validator.py
│   ├── report_saver.py
│   └── task_runner.py
│
├── reports/
│
├── run_task1.py
├── run_task2.py
├── run_task3.py
├── main.py
│
├── requirements.txt
├── .gitignore
├── .env
└── README.md
```

## 9. Installation and Setup

### Prerequisites

- Python 3.10 or later.
- Visual Studio Code or another Python IDE.
- Internet connection.
- Google Gemini API key.

### Step 1: Clone the Repository

```bash
git clone <your-github-repository-url>
```

Navigate into the project directory:

```bash
cd sethu_ai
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

Create a `.env` file in the project root directory.

Add your Gemini API key:

```env
GOOGLE_API_KEY=your_gemini_api_key
```

Replace the placeholder with your actual API key.

**Important:** Never upload your `.env` file or API key to GitHub.

### Step 5: Run the Application

```bash
python main.py
```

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

The application generates the analysis using Gemini and displays the results.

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

- API keys are stored in environment variables.
- The `.env` file is excluded through `.gitignore`.
- Missing API keys are detected during initialization.
- API errors are classified and displayed with appropriate messages.
- Gemini's configured retry mechanism handles supported transient failures.
- Generated reports use UTF-8 encoding.
- Timestamp-based filenames reduce accidental report overwriting.

## Automated Testing

Automated tests help keep the application reliable as it changes by checking its validation, report-saving, task-execution, Gemini error-handling, and security-related behaviour. The suite uses Python's built-in `unittest` framework together with mocks and temporary directories.

Run all tests from the project root:

```bash
python -m unittest discover -s tests -v
```

Each `ok` result means a test passed; failures include the test name and details needed to investigate. The tests mock Gemini and file-system error paths, so they do not require a real Gemini API key, do not consume API credits, do not modify `.env`, and do not write reports outside temporary test directories.

## 13. Future Enhancements

- Graphical user interface using Streamlit or React.
- PDF report generation.
- Report history and comparison.
- Advanced factual accuracy evaluation.
- More automation feasibility analysis scenarios.
- Visualization of AI-generated risk assessments.
- Database integration for report management.

## 14. Conclusion

The AI Automation Analysis System demonstrates how Large Language Models can be integrated into a modular Python application to perform structured feasibility analysis.

By evaluating e-commerce, medical, and quantum computing scenarios, the project highlights the importance of balancing automation capabilities with reliability, safety, and human supervision.

The system demonstrates practical implementation of Python, LangChain, Gemini API integration, prompt engineering, automated validation, and report generation.
