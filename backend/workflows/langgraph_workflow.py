from agents.main_intent_classifier import main_intent_classifier
from agents.sub_intent_classifier import sub_intent_classifier
from utils.clean_sql_query import clean_sql_query
from models.bot_state import BotState

from langgraph.graph import StateGraph
import pandas as pd

from agents.paraphrase_agent import paraphrase_agent
from agents.query_generation_agent import sql_generation_agent
from agents.query_evaluator_executor_agent import sql_evaluator_executor_agent
from agents.result_decider_agent import result_decider_agent
from agents.result_agent import result_agent
from agents.graph_sketch_agent import generate_plot_code, execute_plot_code
from agents.follow_up_classifier_agent import follow_up_classifier_agent
from agents.history_selecter_agent import history_selector_agent

import traceback

from agents.summary_from_prompt_agent import summary_from_prompt_agent

from workflows.history import classify_intent


def follow_up_classifier_node(state: BotState) -> BotState:
    prompt = state.get("prompt", "")

    semantic_intent, score, relevant_history = classify_intent(prompt, similarity_threshold=0.25, top_k=3)
    print("Semantic intent:", semantic_intent)
    print("Follow-up score:", score)

    # If embedding similarity is low, treat as new query without LLM call
    if score < 0.2:
        is_follow_up = False
        print("Embedding similarity low (<0.5), treating as new query.")
    else:
        # Embedding similarity moderate/high, call LLM classifier for tie-break
        llm_follow_up = follow_up_classifier_agent(prompt)
        print("LLM Follow up:", llm_follow_up)
        is_follow_up = llm_follow_up

    print("Final follow-up intent:", is_follow_up)
    return {**state, "follow_up": is_follow_up}



def summary_from_prompt_node(state: BotState) -> BotState:
    paraphrased = state.get("paraphrased_prompt") or state.get("prompt")
    result = state.get("result")
    history = state.get("history", [])

    result_summary = None
    result_table = None

    if result:
        if isinstance(result, dict):
            if "message" in result:
                result_summary = result["message"]
            if "preview" in result:
                preview = result["preview"]
                if isinstance(preview, list):
                    preview_rows = preview[:3]
                    result_summary = "\n".join(str(row) for row in preview_rows)
                    result_table = preview_rows
                else:
                    result_summary = str(preview)
            else:
                result_summary = str(result)
        else:
            result_summary = str(result)

    try:
        summary = summary_from_prompt_agent(paraphrased, result_summary, result_table, history)
        return {**state, "result_summary": summary}
    except Exception as e:
        # Log error somewhere if needed
        return {**state, "result_summary": "Here is the result based on your request."}


def main_intent_classifier_node(state):
    prompt = state["prompt"]
    df = state.get("active_data")
    if df is None or (isinstance(df, pd.DataFrame) and df.empty):
        df = state.get("excel_data")
    intent = main_intent_classifier(prompt, df)
    state["main_intent"] = intent
    return state


def sub_intent_classifier_node(state):
    prompt = state["prompt"]
    intent = sub_intent_classifier(prompt)
    state["sub_intent"] = intent
    return state


from workflows.history import retrieve_relevant_history

_cached_preview_dfs = {}


def paraphrase_node(state: BotState) -> BotState:
    prompt = state.get("prompt", "")
    follow_up = state.get("follow_up", False)

    previews = []
    if follow_up:
        # Retrieve relevant history only if follow-up
        relevant_history = retrieve_relevant_history(prompt)
        for entry in relevant_history:
            preview = entry.get("result", {}).get("preview")
            if preview:
                previews.append(preview)

    state_with_previews = {**state, "history_previews": previews}
    new_state = paraphrase_agent(state_with_previews)

    if previews:
        preview_key = str(previews[0])
        if preview_key not in _cached_preview_dfs:
            _cached_preview_dfs[preview_key] = pd.DataFrame(previews[0])
        active_data = _cached_preview_dfs[preview_key]
    else:
        # If not follow-up or no relevant previews, use original excel_data
        active_data = state.get("excel_data")
    print("Active DATA:", active_data)
    return {
        **new_state,
        "active_data": active_data
    }


def other_node(state: BotState) -> BotState:
    return {
        **state,
        "result": {
            "status": "success",
            "type": "text",
            "message": "Sorry, I didn't understand your request. Please try again.",
        },
        "result_summary": "Sorry, I didn't understand your request. Please ask questions about the data you provided."
    }


def fallback_node(state: BotState) -> BotState:
    return {
        **state,
        "result": {
            "status": "error",
            "type": "error",
            "message": "Sorry, an error has occurred. Please try again.",
        },
        "result_summary": "Sorry, an error has occurred. Please try again."
    }


def sql_generation_node(state: BotState) -> BotState:
    paraphrased_question = state.get("paraphrased_prompt", "")
    df = state.get("active_data")
    if df is None or (isinstance(df, pd.DataFrame) and df.empty):
        df = state.get("excel_data")

    columns = list(df.columns) if (df is not None and isinstance(df, pd.DataFrame) and not df.empty) else []

    try:
        sql_query = sql_generation_agent(paraphrased_question, columns)
        cleaned_query = clean_sql_query(sql_query)
        return {
            **state,
            "result": {
                "status": "success",
                "type": "text",
                "message": "SQL query generated successfully.",
                "sql_query": cleaned_query
            }
        }
    except Exception as e:
        return {
            **state,
            "result": {
                "status": "error",
                "type": "error",
                "message": f"SQL generation failed: {str(e)}"
            }
        }


from workflows.history import save_history_with_embeddings

def sql_evaluator_executor_node(state: BotState) -> BotState:
    sql_query = state.get("result", {}).get("sql_query")
    df = state.get("active_data")
    if df is None or (isinstance(df, pd.DataFrame) and df.empty):
        df = state.get("excel_data")

    if sql_query is None or df is None:
        return {
            **state,
            "query_valid": False,
            "result": {
                "status": "error",
                "type": "error",
                "message": "SQL query or data missing for execution."
            }
        }
    if not isinstance(df, pd.DataFrame):
        return {
            **state,
            "query_valid": False,
            "result": {
                "status": "error",
                "type": "error",
                "message": "Data is not a valid pandas DataFrame."
            }
        }

    valid, query_result = sql_evaluator_executor_agent(sql_query, df)

    if not valid:
        return {
            **state,
            "query_valid": False,
            "result": {
                "status": "error",
                "type": "error",
                "message": query_result
            }
        }

    try:
        preview = (
            query_result.to_dict(orient="records")
            if isinstance(query_result, pd.DataFrame)
            else query_result
        )

        save_history_with_embeddings(state.get("prompt"), {
            "preview": preview,
            "row_count": len(preview) if isinstance(preview, list) else 0
        })

        return {
            **state,
            "query_valid": True,
            "result": {
                "status": "success",
                "type": "table",
                "message": "Query executed successfully.",
                "preview": preview,
                "row_count": len(preview) if isinstance(preview, list) else 0
            }
        }
    except Exception as e:
        return {
            **state,
            "query_valid": False,
            "result": {
                "status": "error",
                "type": "error",
                "message": f"Failed to process query results: {str(e)}"
            }
        }


def result_decider_node(state: BotState) -> BotState:
    valid = state.get("query_valid", False)
    result = state.get("result")

    if result.get("status") != "error" and (result.get("type") == "plotly" or result.get("type") == "image"):
        valid = True

    decided_result = result_decider_agent(valid, result)

    if isinstance(decided_result, dict):
        return {**state, "result": decided_result}
    else:
        return {
            **state,
            "result": {
                "status": "error",
                "type": "error",
                "message": str(decided_result)
            }
        }


def result_node(state: BotState) -> BotState:
    result = state.get("result")

    try:
        result_payload = result_agent(result)

        local_history = state.get("history", [])
        new_entry = {"prompt": state.get("prompt"), "result": result_payload}
        local_history = local_history + [new_entry]

        if isinstance(result_payload, dict):
            return {
                **state,
                "result": result_payload,
                "history": local_history,
            }
        else:
            return {
                **state,
                "result": {
                    "status": "success",
                    "type": "text",
                    "message": str(result_payload)
                },
                "history": local_history,
            }
    except Exception:
        return {
            **state,
            "result": {
                "status": "error",
                "type": "error",
                "message": "Failed to generate response.",
                "traceback": traceback.format_exc()
            }
        }


def graph_sketch_node(state: BotState) -> BotState:
    prompt = state.get("prompt", "")
    df = state.get("active_data")
    if df is None or (isinstance(df, pd.DataFrame) and df.empty):
        df = state.get("excel_data")

    if df is None:
        return {
            **state,
            "result": {
                "status": "error",
                "type": "error",
                "message": "No data provided for plotting."
            }
        }
    if not isinstance(df, pd.DataFrame) or df.empty:
        return {
            **state,
            "result": {
                "status": "error",
                "type": "error",
                "message": "Data for plotting is invalid or empty."
            }
        }

    # Detect date columns explicitly
    date_cols = [col for col in df.columns if "date" in col.lower()]

    try:
        plot_code = generate_plot_code(prompt, df.columns.tolist(), date_columns=date_cols)
        plot_output = execute_plot_code(df, plot_code)

        if plot_output["type"] == "error":
            return {
                **state,
                "result": {
                    "status": "error",
                    "type": "error",
                    "message": plot_output["message"],
                    "code": plot_output.get("code", "")
                }
            }
        elif plot_output["type"] == "plotly":
            plot_json_str = plot_output["content"]
            return {
                **state,
                "result": {
                    "status": "success",
                    "type": "plotly",
                    "plot_json": plot_json_str,
                    "message": "Interactive plot generated successfully."
                }
            }
        elif plot_output["type"] == "image":
            return {
                **state,
                "result": {
                    "status": "success",
                    "type": "image",
                    "image_base64": plot_output["content"],
                    "message": "Static plot generated successfully."
                }
            }
        else:
            return {
                **state,
                "result": {
                    "status": "error",
                    "type": "error",
                    "message": "Unknown plot output type."
                }
            }
    except Exception as e:
        return {
            **state,
            "result": {
                "status": "error",
                "type": "error",
                "message": f"Graph generation failed: {str(e)}"
            }
        }

# Build workflow function

def build_langgraph_workflow():
    graph = StateGraph(BotState)

    # Add existing nodes
    graph.add_node("main_intent_classifier", main_intent_classifier_node)
    graph.add_node("sub_intent_classifier", sub_intent_classifier_node)
    graph.add_node("follow_up_classifier", follow_up_classifier_node)  # NEW NODE
    graph.add_node("other", other_node)
    graph.add_node("fallback", fallback_node)
    graph.add_node("paraphrase", paraphrase_node)
    graph.add_node("sql_generation", sql_generation_node)
    graph.add_node("sql_evaluator_executor", sql_evaluator_executor_node)
    graph.add_node("result_decider", result_decider_node)
    graph.add_node("result", result_node)
    graph.add_node("graph_sketch", graph_sketch_node)
    graph.add_node("summary_from_prompt", summary_from_prompt_node)

    # Existing routers
    def main_router(state: BotState):
        intent = state.get("main_intent")
        if intent == "analyze_file":
            return "sub_intent_classifier"
        elif intent == "other":
            return "other"
        else:
            return "fallback"

    def sub_router(state: BotState):
        sub_intent = state.get("sub_intent")
        if sub_intent in ["retrieve_data", "graph_sketch"]:
            return "follow_up_classifier"  # ROUTE TO FOLLOW UP CLASSIFIER
        else:
            return "fallback"

    graph.set_entry_point("main_intent_classifier")
    graph.add_conditional_edges("main_intent_classifier", main_router, {
        "sub_intent_classifier": "sub_intent_classifier",
        "other": "other",
        "fallback": "fallback"
    })
    graph.add_conditional_edges("other", lambda s: "result", {"result": "result"})

    graph.add_conditional_edges("sub_intent_classifier", sub_router, {
        "follow_up_classifier": "follow_up_classifier",
        "fallback": "fallback"
    })

    # Route from follow_up_classifier to paraphrase as usual
    graph.add_conditional_edges("follow_up_classifier", lambda s: "paraphrase", {
        "paraphrase": "paraphrase"
    })

    # After paraphrase, route based on sub_intent
    def post_paraphrase_router(state: BotState):
        if state.get("sub_intent") == "graph_sketch":
            return "graph_sketch"
        else:
            return "sql_generation"

    graph.add_conditional_edges("paraphrase", post_paraphrase_router, {
        "graph_sketch": "graph_sketch",
        "sql_generation": "sql_generation"
    })

    # Rest remains the same...
    graph.add_conditional_edges("sql_generation", lambda s: "sql_evaluator_executor", {"sql_evaluator_executor": "sql_evaluator_executor"})
    graph.add_conditional_edges("sql_evaluator_executor", lambda s: "summary_from_prompt", {"summary_from_prompt": "summary_from_prompt"})
    graph.add_conditional_edges("graph_sketch", lambda s: "summary_from_prompt", {"summary_from_prompt": "summary_from_prompt"})
    graph.add_conditional_edges("summary_from_prompt", lambda s: "result_decider", {"result_decider": "result_decider"})
    graph.add_conditional_edges("result_decider", lambda s: "result", {"result": "result"})

    graph.set_finish_point("result")
    graph.set_finish_point("other")
    graph.set_finish_point("fallback")

    return graph.compile()



