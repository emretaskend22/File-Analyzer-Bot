from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
import pandas as pd


load_dotenv()
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

def main_intent_classifier(query: str, df: pd.DataFrame | None = None) -> str:
    # Prepare data context snippet for the prompt
    data_info = ""
    if df is not None and not df.empty:
        columns = list(df.columns)
        # Limit columns shown to max 10 for brevity
        preview_cols = ", ".join(columns[:10])
        data_info = f"The uploaded data contains columns: {preview_cols}.\n"

    system_prompt = SystemMessage(content=(
        "You are an intent classifier. "
        "Classify user queries into one of two categories ONLY:\n"
        "1. 'analyze_file' - if the query relates to analyzing data files, such as retrieving data, performing calculations, generating reports, creating charts or graphs, data exploration, or anything related to processing an uploaded Excel or CSV file.\n"
        "2. 'other' - if the query does not relate to file analysis, e.g., greetings, chit-chat, unrelated questions.\n"
        f"{data_info}"
        "Your response MUST be exactly one of these two strings: 'analyze_file' or 'other', and nothing else."
    ))
    human_prompt = HumanMessage(content=query)

    response = llm.invoke([system_prompt, human_prompt])
    intent = response.content.strip().lower()

    # Normalize intent
    if intent not in {"analyze_file", "other"}:
        intent = "other"
    return intent

