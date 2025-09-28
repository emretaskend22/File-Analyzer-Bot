# memory/embeddings.py
from langchain_openai import OpenAIEmbeddings
from langgraph.store.memory import InMemoryStore
# memory/history_store.py
import numpy as np

# Use a small, cheap model
embeddings = OpenAIEmbeddings(model="text-embedding-3-small")

store = InMemoryStore()
HISTORY_NAMESPACE = "history"
HISTORY_KEY = "chat_history"

MAX_HISTORY = 100  # or smaller if needed

def normalize(vec):
    norm = np.linalg.norm(vec)
    return vec / norm if norm > 0 else vec

def save_history_with_embeddings(prompt, result):
    vector = embeddings.embed_query(prompt)
    vector = normalize(np.array(vector))  # normalize her
    history_item = store.get(HISTORY_NAMESPACE, HISTORY_KEY)
    if history_item:
        history = history_item.value
    else:
        history = []

    history.append({
        "prompt": prompt,
        "result": result,
        "embedding": vector
    })
    # Keep only last MAX_HISTORY entries
    if len(history) > MAX_HISTORY:
        history = history[-MAX_HISTORY:]

    store.put(HISTORY_NAMESPACE, HISTORY_KEY, history)


def retrieve_relevant_history(prompt, top_k=3):
    history_item = store.get(HISTORY_NAMESPACE, HISTORY_KEY)
    if history_item:
        history = history_item.value
    else:
        history = []

    if not history:
        return []

    query_vec = normalize(np.array(embeddings.embed_query(prompt)))

    scored = []
    for entry in history:
        emb = np.array(entry.get("embedding"))
        if emb.any():
            score = np.dot(query_vec, emb)  # now dot product directly
            scored.append((score, entry))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [entry for _, entry in scored[:top_k]]

def classify_intent(prompt, similarity_threshold=0.7, top_k=3):
    relevant_history = retrieve_relevant_history(prompt, top_k=top_k)
    if not relevant_history:
        return "new", 0.0, []

    query_vec = normalize(np.array(embeddings.embed_query(prompt)))

    scores = []
    for entry in relevant_history:
        emb = np.array(entry.get("embedding"))
        if emb.any():
            cosine_sim = np.dot(query_vec, emb)
            scores.append(cosine_sim)

    # Use average similarity of top_k
    avg_score = sum(scores) / len(scores) if scores else 0.0

    # Optionally: use an adaptive threshold, e.g., max(similarity_threshold, 0.6)
    threshold = similarity_threshold

    if avg_score >= threshold:
        return "related", avg_score, relevant_history
    else:
        return "new", avg_score, relevant_history






