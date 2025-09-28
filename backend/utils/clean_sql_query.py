import re

def clean_sql_query(sql_query: str) -> str:
    cleaned = re.sub(r"```(?:sql)?\n([\s\S]*?)```", r"\1", sql_query).strip()
    cleaned = cleaned.rstrip('; \n\r\t')  # strip trailing semicolons and whitespace
    return cleaned + ";"