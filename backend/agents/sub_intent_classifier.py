from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage



load_dotenv()
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

def sub_intent_classifier(query: str) -> str:
    system_prompt = SystemMessage(content=(
        "You are an intent classifier specialized for file analysis queries. "
        "Classify the query into either 'retrieve_data' or 'graph_sketch'. "
        "Return only the intent string."
    ))
    human_prompt = HumanMessage(content=query)

    response = llm.invoke([system_prompt, human_prompt])
    intent = response.content.strip().lower()

    # Normalize intent
    if intent not in {"retrieve_data", "graph_sketch"}:
        intent = "retrieve_data"  # default fallback
    return intent
