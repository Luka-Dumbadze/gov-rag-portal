# src/document_processor.py

import os
import re
from langchain_community.document_loaders import PDFPlumberLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

class DocumentProcessor:
    def __init__(self):
        # ✅ ცვლილება: გავზარდეთ 1000-დან 3000-მდე, რომ მუხლები არ გაიხლიჩოს
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=3000, 
            chunk_overlap=300,
            # პრიორიტეტი: ვჭრით ახალ მუხლზე, შემდეგ აბზაცებზე
            separators=["\n###MUXLI_", "\n\n", "\n", " ", ""]
        )

    def process_documents(self, file_paths):
        all_documents = []
        for path in file_paths:
            ext = os.path.splitext(path)[1].lower()
            try:
                docs = []
                if ext == ".pdf":
                    loader = PDFPlumberLoader(path)
                    docs = loader.load()
                elif ext == ".txt":
                    loader = TextLoader(path, encoding="utf-8")
                    docs = loader.load()

                if docs:
                    for doc in docs:
                        text = doc.page_content
                        # გასუფთავება
                        text = text.replace("\xa0", " ")
                        text = re.sub(r'\s+', ' ', text)
                        
                        # Smart Tagging
                        text = re.sub(r'(?:მუხლი|Article)\s*(\d+)[\.\s]*', r'\n###MUXLI_\1### ', text, flags=re.IGNORECASE)
                        
                        doc.page_content = text
                        doc.metadata['source'] = os.path.basename(path)

                    split_docs = self.text_splitter.split_documents(docs)
                    all_documents.extend(split_docs)

            except Exception as e:
                print(f"Error processing {path}: {e}")

        return all_documents