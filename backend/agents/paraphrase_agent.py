import pandas as pd
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage

from models.bot_state import BotState

load_dotenv()
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)


def paraphrase_agent(state: BotState) -> BotState:
    question = state.get("prompt", "")
    history_previews = state.get("history_previews", [])

    # Prefer active_data columns if available
    columns = []
    active_data = state.get("active_data")
    excel_data = state.get("excel_data")

    if active_data is not None and isinstance(active_data, pd.DataFrame) and not active_data.empty:
        columns = list(active_data.columns)
    elif excel_data is not None:
        if isinstance(excel_data, pd.DataFrame) and not excel_data.empty:
            columns = list(excel_data.columns)
        elif isinstance(excel_data, list) and len(excel_data) > 0 and isinstance(excel_data[0], dict):
            columns = list(excel_data[0].keys())

    # Format history previews as a short summary or sample rows
    history_context = ""
    if history_previews:
        # Show first 3 rows of the first preview as example
        first_preview = history_previews[0]
        if isinstance(first_preview, list):
            sample_rows = first_preview[:3]
            history_context = "Relevant previous query results:\n"
            history_context += "\n".join(str(row) for row in sample_rows)
        else:
            history_context = f"Relevant previous query result: {str(first_preview)}"

    system_message = SystemMessage(content=(
        "You are an assistant that paraphrases user questions using Excel column context "
        "and relevant previous query results."
    ))
    human_message = HumanMessage(content=(
        f"Columns available: {columns}\n"
        f"{history_context}\n"
        f"Original question: {question}\n"
        f"Please rephrase the question making it clearer and referring to the column names."
    ))

    response = llm.invoke([system_message, human_message])
    paraphrased_text = response.content.strip()

    return {**state, "paraphrased_prompt": paraphrased_text}
