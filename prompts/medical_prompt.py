from langchain_core.prompts import ChatPromptTemplate


def get_medical_prompt():
    return ChatPromptTemplate.from_template("""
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

Prepare a detailed, structured report using the following sections.

1. FEASIBILITY ANALYSIS
   - Explain whether AI automation is feasible in high-criticality
     medical tasks.
   - Distinguish between AI assisting healthcare professionals and
     AI independently making clinical decisions.
   - Explain the importance of accuracy, reliability, validation,
     and human supervision.

2. EXACTLY 5 ADVANTAGES
   - Provide exactly five numbered advantages.
   - Explain each advantage with a practical medical example.

3. EXACTLY 5 DISADVANTAGES
   - Provide exactly five numbered disadvantages.
   - Explain each disadvantage with a practical medical example.

4. MAJOR RISKS
   Discuss important risks, including:
   - Incorrect diagnosis or clinical recommendations
   - Patient data privacy and security breaches
   - Algorithmic bias and unequal treatment
   - AI hallucinations and unreliable outputs
   - System failures and delayed emergency responses
   - Overdependence on automated systems

5. RISK MITIGATION STRATEGIES
   For every major risk, explain practical mitigation measures.
   Include:
   - Human-in-the-loop supervision
   - Clinical validation and testing
   - Data protection and access control
   - Continuous monitoring and auditing
   - Emergency escalation procedures
   - Fail-safe mechanisms and manual alternatives

6. FINAL RECOMMENDATION
   - Identify which medical tasks AI can reasonably assist with.
   - Identify which tasks must retain qualified human decision-making.
   - Explain whether fully autonomous medical decision-making
     should be permitted.
   - Give a clear final recommendation.

IMPORTANT INSTRUCTIONS:
- Maintain a professional, technical, and objective tone.
- Provide exactly 5 advantages and exactly 5 disadvantages.
- Do not exaggerate AI capabilities.
- Do not claim AI can guarantee correct diagnoses or outcomes.
- Patient safety must be the highest priority.
- Clearly distinguish assistance from autonomous decision-making.
- Do not provide individual patient diagnosis or treatment advice.
- Use practical examples and meaningful explanations.
""")