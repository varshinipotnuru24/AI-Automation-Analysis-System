from langchain_core.prompts import ChatPromptTemplate


def get_ecommerce_prompt():

    prompt = ChatPromptTemplate.from_template(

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

        2. Provide EXACTLY FIVE advantages (PROS).
           Explain each advantage clearly.

        3. Provide EXACTLY FIVE disadvantages (CONS).
           Explain each disadvantage clearly.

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
        - Use headings and numbered lists.
        - Do not omit any requested section.

        OUTPUT FORMAT:

        # 1. Feasibility of AI Automation

        # 2. Advantages (PROS)
        Provide exactly five points.

        # 3. Disadvantages (CONS)
        Provide exactly five points.

        # 4. Potential Risks

        # 5. Risk Mitigation Strategies

        # 6. Final Recommendation
        """
    )

    return prompt