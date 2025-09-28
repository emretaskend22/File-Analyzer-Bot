import pandas as pd
import pandasql as ps
from typing import Tuple, Union

def sql_evaluator_executor_agent(sql_query: str, df: pd.DataFrame) -> Tuple[bool, Union[pd.DataFrame, str]]:
    try:
        # Run the SQL query on the DataFrame named 'data'
        result = ps.sqldf(sql_query, {"data": df})
        return True, result
    except Exception as e:
        # Return False and the error message if query failed
        return False, str(e)


#TESTING
# df = pd.DataFrame({
#     "Date": ["2024-01-01", "2024-01-02", "2024-01-03"],
#     "Sales": [100, 150, 90],
#     "Region": ["East", "West", "North"]
# })
#
# sql_query = "SELECT Region, SUM(Sales) as TotalSales FROM data GROUP BY Region;"
#
# valid, result = sql_evaluator_executor_agent(sql_query, df)
#
# if valid:
#     print("Query succeeded. Result:")
#     print(result)
# else:
#     print("Query failed with error:")
#     print(result)
