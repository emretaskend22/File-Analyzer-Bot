from langchain_openai import ChatOpenAI
from dotenv import load_dotenv

load_dotenv()
llm = ChatOpenAI(model="gpt-4o", temperature=0)

def summary_from_prompt_agent(
    prompt: str,
    result_summary: str = None,
    result_table: list[dict] = None,
    history: list = None
) -> str:
    system_prompt = (
        "You are an assistant generating a concise and precise summary message for the user. "
        "Briefly introduce the result based on the user's question, the query result, and recent conversation. "
        "Avoid unnecessary details or repetition. Keep it natural and under 2 sentences."
    )

    # Format table preview with only headers and 1 row (to reduce length)
    table_text = ""
    if result_table:
        limited_rows = result_table[:1]  # just 1 row now for brevity
        if limited_rows:
            headers = limited_rows[0].keys()
            lines = [", ".join(headers)]
            for row in limited_rows:
                lines.append(", ".join(str(row[h]) for h in headers))
            table_text = "\n".join(lines)

    # Prepare history text with only 1 last exchange for brevity
    history_text = ""
    if history:
        last_entry = history[-1]
        h_prompt = last_entry.get("prompt", "").strip()
        h_result = last_entry.get("result", {}).get("message", "") or str(last_entry.get("result", ""))
        history_text = f"Last Q: {h_prompt}\nLast A: {h_result}"

    user_message = f"User request: {prompt}\n"
    if result_summary:
        user_message += f"Result summary: {result_summary}\n"
    if table_text:
        user_message += f"Result preview (1 row):\n{table_text}\n"
    if history_text:
        user_message += f"Recent conversation:\n{history_text}\n"

    response = llm.invoke([
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_message}
    ])

    return response.content.strip()





