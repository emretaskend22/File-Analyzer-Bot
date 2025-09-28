from typing import Union
import pandas as pd

def result_decider_agent(valid: bool, result: Union[pd.DataFrame, str]) -> Union[pd.DataFrame, str]:
    if valid:
        if isinstance(result, pd.DataFrame) and result.empty:
            return "The query executed successfully but returned no data."
        return result
    else:
        return f"Failed to execute query. Error: {result}"


