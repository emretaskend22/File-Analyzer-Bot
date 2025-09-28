import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import json
import time

# Page configuration
st.set_page_config(
    page_title="CSV/Excel Analyzer",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for professional styling
st.markdown("""
<style>
    /* Main app styling */
    .main-header {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 10px;
        margin-bottom: 2rem;
        text-align: center;
        color: white;
    }

    .main-header h1 {
        margin: 0;
        font-size: 2.5rem;
        font-weight: 700;
    }

    .main-header p {
        margin: 0.5rem 0 0 0;
        font-size: 1.1rem;
        opacity: 0.9;
    }

    .upload-area {
        border: 2px dashed #667eea;
        border-radius: 10px;
        padding: 2rem;
        text-align: center;
        background-color: #f8f9ff;
        margin: 1rem 0;
    }

    .chat-container {
        max-height: 600px;
        overflow-y: auto;
        padding: 1rem;
        border: 1px solid #e0e0e0;
        border-radius: 10px;
        background-color: #fafafa;
        margin-bottom: 1rem;
    }

    .user-message {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
        color: white !important;
        padding: 1rem !important;
        border-radius: 18px 18px 5px 18px !important;
        margin: 0.5rem 0 !important;
        margin-left: 20% !important;
        box-shadow: 0 2px 10px rgba(102, 126, 234, 0.3) !important;
    }

    .user-message * {
        color: white !important;
    }

    .bot-message {
        background: #2d3748 !important;
        color: #e2e8f0 !important;
        padding: 1rem !important;
        border-radius: 18px 18px 18px 5px !important;
        margin: 0.5rem 0 !important;
        margin-right: 20% !important;
        box-shadow: 0 2px 10px rgba(0, 0, 0, 0.2) !important;
        border: 1px solid #4a5568 !important;
    }

    .bot-message * {
        color: #e2e8f0 !important;
    }

    .bot-message strong {
        color: #90cdf4 !important;
    }

    .metric-card {
        background: white;
        padding: 1.5rem;
        border-radius: 10px;
        box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
        border-left: 4px solid #667eea;
        margin: 1rem 0;
    }

    .status-success {
        color: #28a745;
        font-weight: bold;
    }

    .status-error {
        color: #dc3545;
        font-weight: bold;
    }

    .status-warning {
        color: #ffc107;
        font-weight: bold;
    }

    .stButton > button {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 25px;
        padding: 0.5rem 2rem;
        font-weight: 600;
        transition: all 0.3s ease;
    }

    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 5px 15px rgba(102, 126, 234, 0.4);
    }

    .sidebar-content {
        background: #f8f9ff;
        padding: 1rem;
        border-radius: 10px;
        margin-bottom: 1rem;
    }

    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

API_BASE_URL = "http://host.docker.internal:8000"
  # Adjust to your backend API

class ChatbotUI:
    def __init__(self):
        self.initialize_session_state()

    def initialize_session_state(self):
        if "messages" not in st.session_state:
            st.session_state.messages = []
        if "file_data" not in st.session_state:
            st.session_state.file_data = None
        if "file_metadata" not in st.session_state:
            st.session_state.file_metadata = None
        if "chat_history" not in st.session_state:
            st.session_state.chat_history = []

    def render_header(self):
        st.markdown("""
        <div class="main-header">
            <h1>📊 Excel/CSV Analyzer</h1>
            <p>Upload your data files and chat with AI to get insights, analysis, and answers</p>
        </div>
        """, unsafe_allow_html=True)

    def render_sidebar(self):
        with st.sidebar:
            st.markdown("### 📁 File Management")
            uploaded_file = st.file_uploader(
                "Choose a CSV or Excel file",
                type=['csv', 'xlsx', 'xls'],
                help="Upload your data file to start analyzing"
            )
            if uploaded_file is not None:
                if st.button("🚀 Process File", use_container_width=True):
                    self.process_file(uploaded_file)
            if st.session_state.file_metadata:
                st.markdown("---")
                st.markdown("### 📋 File Information")
                metadata = st.session_state.file_metadata

                st.markdown(f"""
                <strong>📊 Rows:</strong> {metadata.get('num_rows', 0):,}<br>
                <strong>📄 Columns:</strong> {len(metadata.get('columns', []))}<br>
                """, unsafe_allow_html=True)

                if metadata.get('columns'):
                    st.markdown("**Columns:**")
                    for i, col in enumerate(metadata['columns'], 1):
                        st.markdown(f"{i}. `{col}`")

            st.markdown("---")
            if st.button("🗑️ Clear Chat", use_container_width=True):
                st.session_state.messages = []
                st.session_state.chat_history = []
                st.rerun()

    def process_file(self, uploaded_file):
        try:
            with st.spinner("Processing file..."):
                files = {"file": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)}
                response = requests.post(f"{API_BASE_URL}/v1/api/upload-file/", files=files)
                if response.status_code == 200:
                    data = response.json()
                    st.session_state.file_metadata = data
                    st.session_state.file_data = data.get('preview', [])
                    st.success(f"✅ File processed successfully! {data.get('num_rows', 0):,} rows loaded.")
                    time.sleep(1)
                    st.rerun()
                else:
                    st.error(f"❌ Error processing file: {response.text}")
        except Exception as e:
            st.error(f"❌ Connection error: {str(e)}")

    def render_data_preview(self):
        if st.session_state.file_data and st.session_state.file_metadata:
            st.markdown("### 👀 Data Preview")
            df = pd.DataFrame(st.session_state.file_data)
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Total Rows", f"{len(df):,}")
            with col2:
                st.metric("Columns", len(df.columns))
            with col3:
                numeric_cols = len(df.select_dtypes(include=['number']).columns)
                st.metric("Numeric Columns", numeric_cols)
            with col4:
                text_cols = len(df.select_dtypes(include=['object']).columns)
                st.metric("Text Columns", text_cols)

            st.dataframe(df.head(100), use_container_width=True, hide_index=True)

            numeric_columns = df.select_dtypes(include=['number']).columns
            if len(numeric_columns) > 0:
                st.markdown("### 📈 Quick Insights")
                with st.expander("📊 Summary Statistics"):
                    st.dataframe(df[numeric_columns].describe(), use_container_width=True)
                if len(numeric_columns) > 1:
                    with st.expander("🔥 Correlation Heatmap"):
                        corr_matrix = df[numeric_columns].corr()
                        fig = px.imshow(
                            corr_matrix,
                            text_auto=True,
                            aspect="auto",
                            color_continuous_scale="RdYlBu_r",
                            title="Correlation Matrix"
                        )
                        st.plotly_chart(fig, use_container_width=True)

    def render_chat_interface(self):
        st.markdown("### 💬 Chat with Your Data")
        chat_container = st.container()

        with chat_container:
            for i, message in enumerate(st.session_state.messages):
                if message["role"] == "user":
                    with st.chat_message("user"):
                        st.write(message["content"])
                else:
                    with st.chat_message("assistant"):
                        # Get bot response dict from chat_history
                        idx = i // 2  # because messages alternate user/bot
                        if idx < len(st.session_state.chat_history):
                            bot_response = st.session_state.chat_history[idx]["bot"]
                            self.render_bot_message(bot_response)
                        else:
                            st.write("...")

        if st.session_state.file_data:
            prompt = st.chat_input("Ask me anything about your data...")
            if prompt:
                with st.spinner("Analyzing..."):
                    response = self.process_query(prompt)

                # Store user message (string)
                st.session_state.messages.append({"role": "user", "content": prompt})

                # Store raw bot response dict in chat_history
                st.session_state.chat_history.append({"user": prompt, "bot": response})

                # Store a placeholder for bot message (content not used, rendering uses chat_history)
                st.session_state.messages.append({"role": "assistant", "content": None})

                st.rerun()
        else:
            st.info("📁 Please upload a file first to start chatting with your data!")

    def process_query(self, prompt: str):
        try:
            payload = {
                "prompt": prompt,
                "data": st.session_state.file_data,
                "history": [
                    {
                        "prompt": entry["user"],
                        "response": entry["bot"]
                    }
                    for entry in st.session_state.chat_history
                ]
            }
            response = requests.post(
                f"{API_BASE_URL}/v1/api/query/",
                json=payload,
                headers={"Content-Type": "application/json"}
            )
            if response.status_code == 200:
                result = response.json()
                return result.get("result", {})
            else:
                return {
                    "status": "error",
                    "message": f"API Error: {response.text}",
                    "type": "error"
                }
        except Exception as e:
            return {
                "status": "error",
                "message": f"Connection error: {str(e)}",
                "type": "error"
            }

    def render_bot_message(self, content):
        status = content.get("status", "unknown")
        message = content.get("message", "")
        msg_type = content.get("type", "text")
        preview_data = content.get("preview", [])
        result_summary = content.get("result_summary")
        if status == "error":
            st.error(
                f"""❌ Error occurred:

        Status: {status}
        Message: {message}
        Type: {msg_type}
        Preview data (first 200 chars): {str(preview_data)[:200]}
        """
            )
            return

        if result_summary:
            st.write(result_summary)

        if msg_type == "plotly":
            plot_json = content.get("plot_json")
            if plot_json:
                try:
                    plot_data = json.loads(plot_json)
                    st.plotly_chart(plot_data, use_container_width=True)
                except Exception as e:
                    st.error(f"Failed to render plot: {e}")
            else:
                st.warning("Plot data missing.")
            return

        if msg_type == "image":
            image_b64 = content.get("image_base64")
            if image_b64:
                st.image(image_b64)
            else:
                st.warning("Image data missing.")
            return

        if preview_data and isinstance(preview_data, list) and len(preview_data) > 0:
            with st.expander("📋 View Data Results"):
                df_preview = pd.DataFrame(preview_data)
                st.dataframe(df_preview, use_container_width=True, hide_index=True)

    def render_example_queries(self):
        if st.session_state.file_data:
            st.markdown("### 💡 Example Questions")

            examples = [
                "What are the main insights from this data?",
                "Show me summary statistics for all numeric columns",
                "What are the top 10 values in the first column?",
                "Are there any missing values in the dataset?",
                "Create a visualization of the data",
                "What correlations exist between numeric columns?",
                "Filter the data where [column] > [value]",
                "Group the data by [column] and show counts"
            ]

            cols = st.columns(2)
            for i, example in enumerate(examples):
                with cols[i % 2]:
                    if st.button(f"💬 {example}", key=f"example_{i}", use_container_width=True):
                        with st.spinner("Analyzing..."):
                            response = self.process_query(example)
                        st.session_state.messages.append({"role": "user", "content": example})
                        st.session_state.chat_history.append({"user": example, "bot": response})
                        st.session_state.messages.append({"role": "assistant", "content": None})
                        st.rerun()

    def run(self):
        self.render_header()
        self.render_sidebar()

        if st.session_state.file_data:
            tab1, tab2 = st.tabs(["💬 Chat", "👀 Data Preview"])
            with tab1:
                self.render_chat_interface()
            with tab2:
                self.render_data_preview()

        else:
            st.markdown("""
            ### 🚀 Welcome to Excel/CSV Analyzer!

            **Get started in 3 simple steps:**

            1. **📁 Upload your file** - Use the sidebar to upload your CSV or Excel file  
            2. **💬 Start chatting** - Ask questions about your data in natural language  
            3. **📊 Get insights** - Receive analysis, visualizations, and answers instantly

            **What you can do:**
            - Ask for summary statistics and insights  
            - Request data filtering and grouping  
            - Generate visualizations and charts  
            - Identify patterns and correlations  
            - Get data quality assessments  
            - And much more!
            """)

if __name__ == "__main__":
    app = ChatbotUI()
    app.run()
