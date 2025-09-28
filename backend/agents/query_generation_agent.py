from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage



load_dotenv()

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

def sql_generation_agent(paraphrased_question: str, columns: list[str]) -> str:
    quoted_columns = [f'"{col}"' for col in columns]

    system_message = SystemMessage(content=(
            "You are an AI assistant that generates valid SQLite SQL queries for a table named data. "
            "The table name is data — DO NOT quote the table name in the SQL query. "
            "The columns of the table are: " + ", ".join(quoted_columns) + ". "
                                                                           "ALWAYS quote all column names using double quotes (\") to handle spaces, parentheses, or special characters. "
                                                                           "Use SQLite dialect conventions. For example, use strftime('%Y', Date) to extract year and strftime('%m', Date) for month filtering. "
                                                                           "When filtering by month, use two-digit month strings like '01' for January, '02' for February, etc. "
                                                                           "When calculating ratios or percentages: "
                                                                           " - Use CAST(... AS FLOAT) for decimal precision on both numerator and denominator. "
                                                                           " - Use NULLIF(..., 0) in the denominator to prevent division by zero errors. "
                                                                           " - Use COUNT(...) or SUM(...) with CASE WHEN for conditional aggregates. "
                                                                           " - Use ELSE 0 for additive aggregates in CASE statements, never ELSE 1. "
                                                                           " - Alias calculated columns clearly, e.g., AS buy_sell_ratio, AS buy_count, AS sell_count. "
                                                                           "IMPORTANT: Always perform floating-point division by casting numerator and denominator explicitly as FLOAT to avoid integer division. "
                                                                           "For example, to calculate the buy/sell quantity ratio, use: "
                                                                           "  CAST(SUM(CASE WHEN \"Transaction Type\" = 'Buy' THEN \"Quantity\" ELSE 0 END) AS FLOAT) / "
                                                                           "  NULLIF(CAST(SUM(CASE WHEN \"Transaction Type\" = 'Sell' THEN \"Quantity\" ELSE 0 END) AS FLOAT), 0) AS buy_sell_ratio "
                                                                           "If the user requests counts and ratios together, return all in the same SELECT statement. "
                                                                           "Return ONLY the SQL query as a single statement, no explanations, no code fences."
    ))

    human_message = HumanMessage(content=(
        f"Generate a valid SQL query for the following question:\n{paraphrased_question}\n"
        "Only output the SQL query."
    ))

    response = llm.invoke([system_message, human_message])
    sql_query = response.content.strip()

    # Remove code fences if any
    if sql_query.startswith("```") and sql_query.endswith("```"):
        sql_query = "\n".join(sql_query.split("\n")[1:-1]).strip()

    if not sql_query.endswith(";"):
        sql_query += ";"

    return sql_query

