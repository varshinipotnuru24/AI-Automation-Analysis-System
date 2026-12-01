from langchain_core.prompts import ChatPromptTemplate


def get_quantum_prompt():
    return ChatPromptTemplate.from_template("""
You are an expert technology consultant specializing in
Artificial Intelligence and Quantum Computing.

Analyze whether low, medium, and high-criticality tasks can
be automated using quantum computing technology.

Prepare a structured report with the following sections.

1. INTRODUCTION
   - Explain Artificial Intelligence (AI).
   - Explain Quantum Computing.
   - Explain the fundamental difference between them.

2. AUTOMATION OF LOW-CRITICALITY TASKS
   - Explain whether quantum computing can automate low-risk tasks.
   - Provide practical examples.
   - Discuss feasibility and limitations.
   - Compare its suitability with conventional AI.

3. AUTOMATION OF MEDIUM-CRITICALITY TASKS
   - Explain whether quantum computing can automate medium-risk tasks.
   - Provide practical examples.
   - Discuss feasibility and limitations.
   - Explain the potential role of hybrid quantum-classical systems.

4. AUTOMATION OF HIGH-CRITICALITY TASKS
   - Explain whether quantum computing can automate high-risk tasks.
   - Provide practical examples.
   - Discuss technical limitations and safety concerns.
   - Explain why human supervision remains important.

5. AI VS QUANTUM COMPUTING COMPARISON

   Compare AI and Quantum Computing using EXACTLY FIVE comparison
   dimensions in a table.

   Include these dimensions:
   - Fundamental working principle
   - Processing and computational approach
   - Current maturity and availability
   - Real-world automation applications
   - Limitations and challenges

6. FINAL CONCLUSION
   - Explain which technology is more practical for current
     real-world automation.
   - Discuss whether quantum computing can replace AI.
   - Explain the future potential of combining AI with
     quantum computing.
   - Provide a clear conclusion for low, medium, and
     high-criticality automation.

IMPORTANT INSTRUCTIONS:
- Provide exactly five comparison dimensions.
- Do not exaggerate quantum computing capabilities.
- Do not claim quantum computers can automatically solve
  every complex problem faster than classical computers.
- Distinguish theoretical possibilities from currently
  available practical applications.
- Explain that quantum computing is not itself an AI system.
- Consider current hardware limitations and practical feasibility.
- Use simple, technical, and professional language.
- Include practical examples.
""")