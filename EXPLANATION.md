# Implementation Details & Design Decisions

## 🎯 Use Case Selection: Government Document Portal
I chose the **Government Document Portal** use case because legal and bureaucratic documents are notoriously difficult for the general public to navigate.
*   **Problem:** Laws are structured in "Articles" and "Clauses", not just paragraphs. Standard RAG often fails to distinguish "Article 5" from "Page 5" or "Chapter 5".
*   **Solution:** A specialized RAG pipeline that understands the structure of Georgian legal texts using Regex tagging and Hybrid Search.

## ⚙️ RAG Pipeline Architecture

The system follows a standard "Load -> Split -> Embed -> Retrieve -> Generate" flow, but with custom modifications for legal texts:

1.  **Ingestion (PDFPlumber):** Used `PDFPlumberLoader` instead of standard `PyPDF` because it handles whitespace and layout better, which is crucial for Georgian font rendering.
2.  **Preprocessing (Smart Tagging):** 
    *   I implemented a **Regex Preprocessor** in `document_processor.py`. 
    *   It scans for patterns like "მუხლი N" (Article N) and inserts a unique anchor tag: `###MUXLI_N###`.
    *   This turns a fuzzy semantic problem into an exact keyword matching problem.
3.  **Chunking:** 
    *   **Size:** Increased to `3000` characters (Overlap `300`). 
    *   **Reason:** Legal articles (like Article 5 in the Constitution) can be long. Smaller chunks (1000 chars) were cutting articles in half, causing the LLM to miss context.
4.  **Retrieval (Ensemble):**
    *   **ExactArticleRetriever:** A custom class I wrote to look specifically for `###MUXLI_N###` tags when a user asks for an article.
    *   **BM25:** For keyword-based lookup.
    *   **FAISS:** For semantic/conceptual lookup.
    *   **Weighting:** The Ensemble Retriever prioritizes Exact matches (60%), falling back to BM25/FAISS if no specific article is requested.
5.  **Generation (Gemini 2.0 Flash):** 
    *   Used `gemini-2.0-flash` for its speed and large context window.
    *   Temperature set to `0.0` to prevent hallucinations in legal contexts.

## 🚧 Challenges & Solutions

### 1. The "Article 5" Problem
*   **Challenge:** When asking "What is Article 5?", standard embeddings returned content *referencing* Article 5 (e.g., Article 45 saying "according to Article 5") instead of the article itself.
*   **Solution:** Implemented Client-side Regex injection. The query "რა არის მე-5 მუხლი" is converted to `###MUXLI_5###` before being sent to the retriever, ensuring a direct hit on the anchor tag.

### 2. Model Versioning
*   **Challenge:** The initial implementation used `gemini-1.5-flash`, which resulted in `404 Not Found` errors due to API deprecation/naming changes.
*   **Solution:** Used the `check_models.py` script to verify available models and switched to the stable `gemini-2.0-flash`.

### 3. Incomplete Answers
*   **Challenge:** Long articles were being truncated in the output.
*   **Solution:** Increased `chunk_size` to 3000 and `max_output_tokens` in the LLM configuration.

## 🔮 Future Improvements
With more time, I would add:
*   **OCR Integration:** To support scanned/image-based government decrees.
*   **Summarization Agent:** A separate chain specifically for summarizing long bills.
*   **Citation Highlighting:** UI feature to scroll to the exact PDF page of the answer.