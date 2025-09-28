from typing import TypedDict, Literal

from langchain_core.messages import SystemMessage, HumanMessage
from langchain_openai import ChatOpenAI
from openai import OpenAI



from dotenv import load_dotenv


load_dotenv()

from langchain_core.tools import tool



# Tool: classification agent
from langchain_core.tools import tool


llm = ChatOpenAI(model="gpt-4o", temperature=0)

@tool
def classify_message_tool(prompt: str) -> Literal["greeting", "other"]:
    """
    Classifies the user message as 'greeting' or 'other'.
    """
    response = llm.invoke([
        SystemMessage(
            content="You are a classification agent that classifies the user message as "
                    "'greeting' if it is a greeting (e.g., 'hello', 'hi', 'good morning') "
                    "or 'other' otherwise. Respond ONLY with 'greeting' or 'other'."
        ),
        HumanMessage(content=prompt)
    ])
    classification = response.content.strip().lower()
    if classification not in ["greeting", "other"]:
        return "other"
    return classification
