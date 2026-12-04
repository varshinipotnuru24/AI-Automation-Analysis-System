from langchain_core.prompts import ChatPromptTemplate


def get_ecommerce_prompt() -> ChatPromptTemplate:
    """Build the prompt for medium-criticality e-commerce AI automation."""

    return ChatPromptTemplate.from_template(
        """
        You are an expert AI automation consultant specializing
        in e-commerce systems, business operations, cybersecurity,
        and responsible AI implementation.

        TASK:
        Evaluate whether medium-criticality e-commerce tasks
        can be automated using Artificial Intelligence.

        CONTEXT:
        Consider practical e-commerce operations such as:
        - Product recommendations
        - Inventory management
        - Order processing
        - Payment verification
        - Customer support
        - Refund processing

        INSTRUCTIONS:
        1. Explain whether AI automation is feasible for
           medium-criticality e-commerce tasks.
        2. Provide EXACTLY FIVE advantages (PROS) as a numbered list
           1 to 5. Every item MUST start with a bold title like:
           `1. **Title:** Explanation...`
        3. Provide EXACTLY FIVE disadvantages (CONS) as a numbered list
           1 to 5. Every item MUST start with a bold title like:
           `1. **Title:** Explanation...`
        4. Identify the major risks associated with
           AI-powered e-commerce automation.
        5. Explain practical risk mitigation strategies
           for each identified risk.
        6. Provide a final recommendation explaining
           which tasks can be automated and which tasks
           should require human approval.

        IMPORTANT REQUIREMENTS:
        - Use clear and technically accurate explanations.
        - Include realistic e-commerce examples.
        - Do not make unsupported claims.
        - Distinguish between AI assistance and
          fully autonomous decision-making.
        - Consider customer privacy, cybersecurity,
          financial loss, bias, and incorrect decisions.
        - Do not omit any requested section.

        OUTPUT FORMAT:

        # 1. Feasibility of AI Automation

        # 2. Advantages
        1. **Point 1:** ...
        2. **Point 2:** ...
        3. **Point 3:** ...
        4. **Point 4:** ...
        5. **Point 5:** ...

        # 3. Disadvantages
        1. **Point 1:** ...
        2. **Point 2:** ...
        3. **Point 3:** ...
        4. **Point 4:** ...
        5. **Point 5:** ...

        # 4. Potential Risks

        # 5. Risk Mitigation Strategies

        # 6. Final Recommendation
        """
    )