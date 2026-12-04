from langchain_core.prompts import ChatPromptTemplate


def get_medical_prompt() -> ChatPromptTemplate:
    """Build the prompt for high-criticality medical AI automation."""

    return ChatPromptTemplate.from_template(
        """
        You are an expert AI healthcare technology and safety consultant.

        Analyze the feasibility of using AI automation in HIGH-CRITICALITY
        medical tasks, where errors may directly affect patient health or life.

        Consider applications such as:
        - Medical diagnosis assistance
        - Medical image analysis
        - Patient monitoring
        - Clinical decision support
        - Medication management
        - Emergency detection and alerts
        - Hospital workflow automation

        INSTRUCTIONS:
        - Maintain a professional, technical, and objective tone.
        - Provide EXACTLY FIVE numbered advantages (1 to 5) under `# 2. Advantages`,
          each starting with a bold title like `1. **Title:** Practical medical example...`.
        - Provide EXACTLY FIVE numbered disadvantages (1 to 5) under `# 3. Disadvantages`,
          each starting with a bold title like `1. **Title:** Practical medical example...`.
        - Do not exaggerate AI capabilities.
        - Do not claim AI can guarantee correct diagnoses or outcomes.
        - Patient safety must be the highest priority.
        - Clearly distinguish assistance from autonomous decision-making.
        - Do not provide individual patient diagnosis or treatment advice.

        OUTPUT FORMAT:

        # 1. Feasibility Analysis

        # 2. Advantages
        1. **Advantage 1:** ...
        2. **Advantage 2:** ...
        3. **Advantage 3:** ...
        4. **Advantage 4:** ...
        5. **Advantage 5:** ...

        # 3. Disadvantages
        1. **Disadvantage 1:** ...
        2. **Disadvantage 2:** ...
        3. **Disadvantage 3:** ...
        4. **Disadvantage 4:** ...
        5. **Disadvantage 5:** ...

        # 4. Major Risks

        # 5. Risk Mitigation Strategies

        # 6. Final Recommendation
        """
    )