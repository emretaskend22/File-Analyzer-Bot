from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

def history_selector_agent(prompt: str, history: list[dict]) -> dict | None:
    if not history:
        return None

    formatted_history = "\n\n".join([
        f"Entry {i}:\n"
        f"User: {entry.get('user', '')}\n"
        f"Bot Preview (first 2 rows): {entry.get('bot', {}).get('preview', [])[:2]}"
        for i, entry in enumerate(history)
        if entry.get('bot', {}).get('preview')
    ])

    system_msg = SystemMessage(
        content=(
            "You are an assistant that selects the single most relevant past table output "
            "to use as context for answering a user's new follow-up query.\n\n"
            "INSTRUCTIONS:\n"
            "1. You will be given a list of previous interactions. Each has:\n"
            "   - The user's original request.\n"
            "   - A preview of the table returned (first 2 rows).\n"
            "2. Compare the new query to each past interaction.\n"
            "3. Relevance is based on:\n"
            "   - Same stock, asset, or entity names.\n"
            "   - Same metrics, columns, or concepts (e.g., 'buy/sell ratio', 'closing price').\n"
            "   - Continuation requests ('now show for June', 'filter only buys').\n"
            "4. Prefer entries with exact or closely matching entities & columns, even if in a different time period.\n"
            "5. You MUST select one and only one matching entry. Never output 'NONE'.\n"
            "6. Output format:\n"
            "   - Respond ONLY with the index number (e.g., 0, 1, 2).\n"
            "   - Never return explanations or extra text.\n\n"
            "IMPORTANT:\n"
            "- Be tolerant to paraphrasing (e.g., 'number of buys' ≈ 'buy count').\n"
            "- Match on meaning, not just exact keywords.\n"
            "- If multiple entries are equally relevant, pick the most recent one."
        )
    )

    human_msg = HumanMessage(
        content=(
            f"Past interactions:\n{formatted_history}\n\n"
            f"Current prompt:\n{prompt}\n"
            f"Which entry (by number) should be used as the context?"
        )
    )

    try:
        response = llm.invoke([system_msg, human_msg])
        result = response.content.strip()
        if result.isdigit():
            index = int(result)
            return history[index] if 0 <= index < len(history) else None
        elif result.upper() == "NONE":
            return None
        return None
    except Exception as e:
        print(f"[History Selector Agent Error]: {e}")
        return None

