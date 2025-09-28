from typing import Union
import pandas as pd


def result_agent(result: Union[pd.DataFrame, str, dict]) -> dict:
    # If result is already a dict with graph info, return as-is
    if isinstance(result, dict):
        # If it looks like a graph result (status + type keys), pass through
        if "status" in result and "type" in result:
            return result

        # Optionally handle other dict types here if needed
        # If it's not recognized as graph result, treat as error message
        return {
            "status": "error",
            "message": str(result)
        }

    # If result is a DataFrame, create preview
    elif isinstance(result, pd.DataFrame):
        preview = result.head(30).to_dict(orient="records")
        return {
            "status": "success",
            "row_count": len(result),
            "preview": preview
        }

    # Otherwise, treat result as an error string
    else:
        return {
            "status": "error",
            "message": str(result)
        }

#TESTING
# df = pd.DataFrame({"Sales": [100, 150], "Region": ["East", "West"]})
# output = result_decider_agent(True, df)  # or False + error message
# formatted = result_agent(output)
# print(formatted)
