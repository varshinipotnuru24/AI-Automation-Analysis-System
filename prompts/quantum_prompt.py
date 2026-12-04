from langchain_core.prompts import ChatPromptTemplate


def get_quantum_prompt() -> ChatPromptTemplate:
    """Build the prompt for comparing AI and quantum computing across task criticalities."""

    return ChatPromptTemplate.from_template(
        """
        You are an expert technology consultant specializing in
        Artificial Intelligence and Quantum Computing.

        Analyze whether low, medium, and high-criticality tasks
        can be automated using quantum computing technology.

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

        OUTPUT FORMAT:

        # 1. Introduction

        # 2. Automation of Low-Criticality Tasks

        # 3. Automation of Medium-Criticality Tasks

        # 4. Automation of High-Criticality Tasks

        # Quantum Computing Comparison
        Provide a Markdown table with a header row, a separator row,
        and EXACTLY FIVE data rows (no empty cells) covering:
        1. Fundamental working principle
        2. Processing and computational approach
        3. Current maturity and availability
        4. Real-world automation applications
        5. Limitations and challenges

        | Dimension | Artificial Intelligence | Quantum Computing |
        | --- | --- | --- |
        | Fundamental working principle | ... | ... |
        | Processing and computational approach | ... | ... |
        | Current maturity and availability | ... | ... |
        | Real-world automation applications | ... | ... |
        | Limitations and challenges | ... | ... |

        # 6. Final Conclusion
        """
    )