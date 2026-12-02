from langchain_core.prompts import ChatPromptTemplate


def get_quantum_prompt():
    return ChatPromptTemplate.from_template("""
You are an expert technology consultant specializing in
Artificial Intelligence and Quantum Computing.

Analyze whether low, medium, and high-criticality tasks
can be automated using quantum computing technology.

Prepare a detailed, technically accurate and professionally
structured report using the following sections.

1. INTRODUCTION

- Explain Artificial Intelligence (AI).
- Explain Quantum Computing.
- Explain their fundamental differences.
- Explain classical bits and quantum bits (qubits).
- Describe superposition, entanglement and quantum interference
  in simple technical language.

2. AUTOMATION OF LOW-CRITICALITY TASKS

- Explain whether quantum computing can automate low-risk tasks.
- Provide practical examples.
- Discuss feasibility and limitations.
- Compare its suitability with conventional AI.
- Explain why classical AI is generally more practical
  for ordinary low-risk automation.

3. AUTOMATION OF MEDIUM-CRITICALITY TASKS

- Explain whether quantum computing can automate medium-risk tasks.
- Provide practical examples.
- Discuss feasibility and limitations.
- Explain potential applications of hybrid quantum-classical systems.
- Discuss the importance of validation and human supervision.

4. AUTOMATION OF HIGH-CRITICALITY TASKS

- Explain whether quantum computing can support high-risk tasks.
- Provide practical examples from healthcare, finance and
  critical infrastructure.
- Discuss technical limitations and safety concerns.
- Explain why current quantum technology is not sufficiently
  mature to independently control safety-critical operations.
- Explain why human supervision and conventional safety
  mechanisms remain essential.

5. AI VS QUANTUM COMPUTING COMPARISON

Compare AI and Quantum Computing using EXACTLY FIVE
comparison dimensions in a Markdown table.

Use these five dimensions:

1. Fundamental working principle
2. Processing and computational approach
3. Current maturity and availability
4. Real-world automation applications
5. Limitations and challenges

Ensure every comparison row contains meaningful information
for both technologies.

6. FINAL CONCLUSION

- Explain which technology is more practical for current
  real-world automation.
- Discuss whether quantum computing can replace AI.
- Explain the future potential of combining AI with
  quantum computing.
- Provide a clear conclusion for low, medium and
  high-criticality automation.

IMPORTANT TECHNICAL ACCURACY INSTRUCTIONS:

- Do not exaggerate quantum computing capabilities.
- Quantum superposition does not mean that a quantum computer
  simply evaluates every possible answer simultaneously and
  makes all answers directly available.
- Explain that quantum algorithms use superposition,
  interference and measurement in specific ways.
- Quantum speedup is problem-dependent and cannot be assumed
  for every computational task.
- Do not claim quantum computers are universally faster
  than classical computers.
- Distinguish theoretical possibilities, experimental
  demonstrations and commercially useful applications.
- Explain current hardware limitations, noise, error correction
  challenges and scalability.
- Explain that quantum computing is not itself an AI system.
- Explain that quantum entanglement creates correlations
  between quantum systems that cannot be explained by
  classical physics.
- Clearly state that entanglement cannot be used to transmit
  information faster than light.
- Never describe entanglement as a method of instantaneous
  communication between distant systems.
- Do not suggest replacing established safety mechanisms
  with experimental quantum technology.
- Clearly distinguish AI automation from quantum-assisted
  computation.
- Use realistic examples and avoid inventing deployed
  real-world applications.
- Use simple, technical and professional language.
- Maintain a balanced and evidence-based explanation.
- Provide exactly five comparison dimensions.
""")