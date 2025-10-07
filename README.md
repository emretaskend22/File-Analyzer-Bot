# 📊 Excel-CSV-Analyzer-Bot

An **AI-powered chatbot** that analyzes Excel/CSV files, answers natural language queries, generates SQL automatically, and produces visualizations — all from your dataset.



## ✨ Features
- 🧠 **Natural Language Understanding**  
  Ask questions in plain English, and the bot will understand your intent.

- 📑 **Automatic SQL Generation**  
  Converts your question into SQL queries and executes them on your dataset.

- 📊 **Interactive Visualizations**  
  Generates graphs (via Plotly/Matplotlib) from your data on demand.

- 🔁 **Follow-up Support**  
  Handles context-aware follow-up questions using conversation history.

- 📝 **Summarized Responses**  
  Produces concise summaries of query results.

- ⚡ **Multi-Agent Workflow**  
  Modular LangGraph pipeline with intent classification, query generation, evaluator, and result decider agents.



## 🛠️ Tech Stack
- **Backend:** Python 3, Langchain, LangGraph, Pandas, FastAPI (optional for deployment)  
- **AI/LLM:** OpenAI GPT-based agents (paraphrasing, SQL generation, summarization)  
- **Visualization:** Plotly / Matplotlib  
- **Version Control:** Git + GitHub


  ### 🧮 Data Engineering Libraries
- **Data Handling:** Pandas, PyArrow, SQLite (in-memory query engine)  
- **Validation:** Pydantic / Great Expectations (optional for schema and data checks)  
- **ETL Automation:** Custom Python modules for ingestion and transformation  
- **Optimization:** Dynamic context selection, SQL optimization, and caching mechanisms  
- **Scalable Design:** Easily extendable to connect with data warehouses (Snowflake, BigQuery, DuckDB, etc.)


## 🧱 Data Engineering Pipeline

The backend is designed as a modular pipeline that automates the complete **data engineering lifecycle**, from ingestion to visualization.

1. **Data Ingestion** → Reads CSV/Excel files using Pandas, automatically infers schema and validates data types.  
2. **Preprocessing** → Detects numeric, categorical, and datetime columns, and normalizes types for consistency.  
3. **Query Translation Layer** → Converts user’s natural language questions into optimized SQL queries.  
4. **Execution Layer** → Executes queries efficiently on in-memory datasets via SQLite or Pandas backend.  
5. **Aggregation & Caching** → Reuses previous computation results to reduce latency and improve performance.  
6. **Visualization Layer** → Transforms query results into interactive charts and plots (via Plotly/Matplotlib).  

This architecture ensures **data consistency**, **query optimization**, and **scalable performance**, combining AI capabilities with solid data engineering principles.



## 🏗️ Agentic Flow

This diagram shows the multi-agent workflow of the chatbot, illustrating how the user query moves through different agents:

1. **Main Intent Classifier** → detects the type of request as analyze_file or other.  
2. **Sub Intent Classifier** → identifies the specific action graph_sketch or query.  
3. **Follow-up Classifier** → checks if the query is a continuation of previous context.  
4. **Paraphrase Agent** → rephrases the query for better SQL generation.  
5. **SQL Generation** → creates the specific SQL code.
6. **SQL Evaluator Executor** → evalutes the SQL code and if it is correct it executes it.
7. **Graph Sketch** → generates charts if required.
8. **Summary From Prompt** → formats the output and provides concise summaries in natural language.
9. **Result Decider** → Checks everything is in correct format.
10. **Result** → Concludes the flow accordingly.


<img src="screenshots/agentic-flow.png" alt="Agentic Flow" width="600" height="600">



## 🚀 Running the Project

1. Clone this repo
2. Install Docker & Docker Compose
3. Run the project (replace `sk-xxxxx` with your OpenAI API key):

```bash
OPENAI_API_KEY=sk-xxxxx docker-compose up --build
```
Backend runs at http://localhost:8000

Frontend runs at http://localhost:8501

Open your browser at http://localhost:8501 to interact with the chatbot.

## 📸 Screenshots

### 1. Main screen
The starting interface of the chatbot where users can upload their dataset and interact with the bot.  
![Main Screen](screenshots/main-screen.png)

### 2. Chart sketch
The user asks the bot to create a bar chart, and the bot generates it interactively.  
![Chart Sketch](screenshots/chart-sketch.png)

### 3. Query execution
After the chart, the user asks a data-related query, and the bot executes it, returning the results.  
![Query](screenshots/query.png)

### 4. Data preview
Displays a preview of the uploaded dataset and precomputed features.  
![Data Preview](screenshots/data-preview.png)

### 5. Quick insights
Shows precomputed statistics for the dataset, such as mean, median, and standard deviation.  
![Quick Insights](screenshots/quick-insights.png)

### 6. Correlation heat map
Visual representation of correlations between different columns in the dataset.  
![Heat Map](screenshots/heat-map.png)






