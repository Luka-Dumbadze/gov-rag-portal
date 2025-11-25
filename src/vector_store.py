import re
from typing import List
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_community.retrievers import BM25Retriever
from langchain.retrievers import EnsembleRetriever
from langchain_core.retrievers import BaseRetriever
from langchain_core.callbacks import CallbackManagerForRetrieverRun
from langchain_core.documents import Document

# ✅ ახალი კლასი: ზუსტი მუხლის მაძიებელი
class ExactArticleRetriever(BaseRetriever):
    documents: List[Document]

    def _get_relevant_documents(
        self, query: str, *, run_manager: CallbackManagerForRetrieverRun
    ) -> List[Document]:
        
        # ვცდილობთ ვიპოვოთ მუხლის ნომერი კითხვიდან (მაგ: "###MUXLI_5###" ან "მუხლი 5")
        # ეს Regex იჭერს ციფრს, თუ ის არის ტეგში ან უბრალოდ "მუხლი 5"
        match = re.search(r'(?:MUXLI_|მუხლი\s+|მე-)(\d+)', query, re.IGNORECASE)
        
        if match:
            article_num = match.group(1)
            target_tag = f"###MUXLI_{article_num}###"
            
            # გავდივართ ყველა დოკუმენტში და ვეძებთ ზუსტ ტეგს
            exact_matches = []
            for doc in self.documents:
                if target_tag in doc.page_content:
                    # პრიორიტეტს ვანიჭებთ ამ დოკუმენტს
                    exact_matches.append(doc)
            
            if exact_matches:
                return exact_matches

        return []

class VectorStoreManager:
    def __init__(self, api_key=None):
        self.embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
        self.vector_store = None
        self.documents = []

    def create_vector_store(self, documents):
        if not documents:
            raise ValueError("No documents provided")
        self.documents = documents
        self.vector_store = FAISS.from_documents(documents, self.embeddings)
        return self.vector_store

    def get_retriever(self):
        if not self.vector_store:
            raise ValueError("Vector store not initialized")
        
        # 1. Exact Retriever (ჩვენი ახალი ლოგიკა - უმთავრესი პრიორიტეტი)
        exact_retriever = ExactArticleRetriever(documents=self.documents)
        
        # 2. BM25 (საკვანძო სიტყვები)
        bm25_retriever = BM25Retriever.from_documents(self.documents)
        bm25_retriever.k = 3
        
        # 3. FAISS (აზრობრივი)
        faiss_retriever = self.vector_store.as_retriever(search_kwargs={"k": 3})
        
        # Ensemble: Exact-ს ვაძლევთ მაღალ წონას (0.6), დანარჩენებს ნაკლებს
        # თუ Exact-მა რამე იპოვა, ის იქნება სიის თავში
        return EnsembleRetriever(
            retrievers=[exact_retriever, bm25_retriever, faiss_retriever],
            weights=[0.6, 0.2, 0.2]
        )