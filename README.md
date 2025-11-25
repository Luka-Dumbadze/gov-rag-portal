# 🏛️ GovInfo - Government Document RAG Portal

This project is a **Multi-Document RAG (Retrieval-Augmented Generation) Chatbot** designed to assist citizens and civil servants in navigating complex government regulations, laws, and decrees. It uses **LangChain**, **Google Gemini 2.0**, and a **Hybrid Retrieval System** (BM25 + FAISS) to provide accurate, citation-backed answers.

## 🚀 Features
*   **Hybrid Search:** Combines Semantic Search (FAISS) with Keyword Search (BM25) for high precision.
*   **Smart Tagging:** Automatically detects legal articles (e.g., "Article 5") and tags them for exact retrieval.
*   **Multi-File Support:** Upload multiple PDF/TXT files simultaneously.
*   **Citation System:** Answers include references to the specific source document and text chunk.
*   **Memory:** Supports conversational history.

## 🛠️ Tech Stack
*   **LLM:** Google Gemini 2.0 Flash (via `langchain-google-genai`)
*   **Embeddings:** HuggingFace (`all-MiniLM-L6-v2`)
*   **Vector DB:** FAISS (CPU)
*   **Framework:** LangChain & Streamlit
*   **Processing:** PDFPlumber for accurate text extraction

## 📦 Installation

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/yourusername/gov-rag-portal.git
    cd gov-rag-portal
    ```

2.  **Create Virtual Environment:**
    ```bash
    python -m venv venv
    source venv/bin/activate  # On Windows: venv\Scripts\activate
    ```

3.  **Install Dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Setup API Key:**
    Create a `.env` file in the root directory:
    ```env
    GOOGLE_API_KEY=your_google_api_key_here
    ```

5.  **Run the App:**
    ```bash
    streamlit run main.py
    ```

## 🧪 Usage
1.  Open the sidebar and upload PDF documents (e.g., "Constitution of Georgia").
2.  Click **"განახლება" (Update Database)**.
3.  Ask questions like:
    *   "რა არის მე-5 მუხლი?" (What is Article 5?)
    *   "რას ამბობს კონსტიტუცია ბიუჯეტზე?" (What does the Constitution say about the budget?)