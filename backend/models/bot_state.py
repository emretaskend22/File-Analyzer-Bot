from typing import TypedDict, Literal
import pandas as pd


class BotState(TypedDict):
    prompt: str | None
    paraphrased_prompt: str | None
    main_intent: str | None
    sub_intent: str | None
    response: str | None
    result: dict | None
    excel_data: pd.DataFrame | None
    active_data: pd.DataFrame | None  # ✅ This holds the latest filtered dataset
    query_valid: bool | None
    history: list[dict] | None
    follow_up: bool | None
    result_summary: str | None
    history_previews: list[dict] | None




