# backend/business/system_service.py

import pandas as pd
from io import BytesIO, StringIO
from fastapi import UploadFile, HTTPException
from workflows.langgraph_workflow import build_langgraph_workflow
from io import StringIO, BytesIO
import numpy as np
import json

# Build workflow once on import
workflow = build_langgraph_workflow()
import logging
logger = logging.getLogger("uvicorn.error")

async def process_upload_file(file: UploadFile) -> dict:
    """
    Processes an uploaded Excel or CSV file and returns its metadata and preview.
    """
    if not file.filename.endswith(('.xlsx', '.xls', '.csv')):
        raise HTTPException(
            status_code=400,
            detail="File must be an Excel (.xlsx/.xls) or CSV (.csv) file"
        )

    contents = await file.read()
    try:
        if file.filename.endswith('.csv'):
            s = contents.decode('utf-8')
            df = pd.read_csv(StringIO(s))
        else:
            df = pd.read_excel(BytesIO(contents), engine="openpyxl")
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error reading file: {str(e)}")

    # Replace NaN, Inf, -Inf with None so it's JSON serializable
    df = df.replace([np.nan, np.inf, -np.inf], None)

    excel_data = df.to_dict(orient="records")
    columns = df.columns.tolist()

    return {
        "columns": columns,
        "num_rows": len(df),
        "preview": excel_data  # Full preview; frontend can limit display if needed
    }

async def process_query_file(prompt: str, data: list[dict], history: list[dict] | None = None) -> dict:
    try:
        df = pd.DataFrame(data)
        initial_state = {
            "prompt": prompt,
            "excel_data": df,
            "history": history or []
        }
        result_state = workflow.invoke(initial_state)
        result = result_state.get("result")
        result_summary = result_state.get("result_summary", None)
        preview = result_state.get("active_data", [])

        if isinstance(result, dict) and "status" in result:
            if result.get("status") == "success" and result.get("type") == "plotly":
                plot_json = result.get("plot_json")
                if plot_json:
                    if isinstance(plot_json, dict):
                        # Serialize dict → JSON string
                        try:
                            result["plot_json"] = json.dumps(plot_json)
                        except Exception as e:
                            return {
                                "result": {
                                    "status": "error",
                                    "type": "error",
                                    "message": f"Failed to serialize plot JSON: {e}"
                                }
                            }
                    elif isinstance(plot_json, str):
                        # Validate if already valid JSON string
                        try:
                            json.loads(plot_json)
                        except Exception as e:

                            return {
                                "result": {
                                    "status": "error",
                                    "type": "error",
                                    "message": f"plot_json string is invalid JSON: {e}"
                                }
                            }

            # Add the result summary
            result["result_summary"] = result_summary

            return {"result": result}

        else:
            # If result not a dict or no status key, return as simple text response with preview
            return {
                "result": {
                    "status": "success",
                    "type": "text",
                    "message": str(result),
                    "preview": preview if isinstance(preview, list) else [],
                    "result_summary": result_summary
                }
            }

    except Exception as e:
        return {
            "result": {
                "status": "error",
                "type": "error",
                "message": f"❌ Processing error: {str(e)}",
            }
        }


