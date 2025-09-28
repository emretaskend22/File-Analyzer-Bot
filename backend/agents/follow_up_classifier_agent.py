from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
import logging

# Setup logging for debugging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

load_dotenv()
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)


def format_conversation_history(history: list[dict], max_turns: int = 3) -> str:
    if not history or not isinstance(history, list):
        return "(No previous conversation)"

    recent_history = history[-max_turns:] if len(history) >= max_turns else history

    formatted_turns = []
    for i, turn in enumerate(recent_history):
        if not isinstance(turn, dict):
            continue

        user_input = turn.get('prompt', '') or turn.get('query', '') or ''
        if not user_input:
            continue

        assistant_response = ""
        res = turn.get('result')
        if res:
            if isinstance(res, dict):
                assistant_response = res.get('message') or str(res)
            else:
                assistant_response = str(res)

        formatted_turns.append(
            f"[Turn {len(formatted_turns) + 1}]\nUser: {user_input.strip()}\nAssistant: {assistant_response.strip()}"
        )
    return "\n\n".join(formatted_turns) if formatted_turns else "(No valid conversation history)"


def follow_up_classifier_agent(prompt: str) -> bool:
    if not prompt or not isinstance(prompt, str):
        return False

    prompt = prompt.strip()
    if not prompt:
        return False

    system_msg = SystemMessage(content="""
    You are a classifier that labels a user prompt as either 'follow_up' or 'new_query'.

    Definitions:
    - follow_up: The prompt explicitly depends on or references previous conversation results or outputs.
    - new_query: The prompt is independent or applies new filters/scopes without explicit references.

    Rules:
    - Only label as follow_up if the prompt contains explicit references like "using this table", "these results", "based on previous output", or "those rows".
    - Ignore similarity in topic or keywords alone.
    - Respond ONLY with one label: follow_up or new_query.
    """)

    human_msg = HumanMessage(content=f"User prompt:\n{prompt}\nClassification:")

    try:
        response = llm.invoke([system_msg, human_msg])
        classification = response.content.strip().lower()
        if "follow_up" in classification:
            return True
        elif "new_query" in classification:
            return False
        else:
            logger.warning(f"Unexpected classifier response: {classification}")
            return False
    except Exception as e:
        logger.error(f"Error in follow-up classifier: {e}")
        return False
