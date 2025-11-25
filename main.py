import streamlit as st
import os
import shutil
from dotenv import load_dotenv
from src.document_processor import DocumentProcessor
from src.vector_store import VectorStoreManager
from src.chatbot import GovChatbot
from src.utils import save_uploaded_file
from langchain_core.messages import HumanMessage, AIMessage

load_dotenv()

st.set_page_config(page_title="GovInfo Portal", page_icon="🏛️", layout="wide")

st.title("🏛️ GovInfo - სამთავრობო დოკუმენტების პორტალი")
st.markdown("ეს სისტემა იყენებს **Hybrid RAG** ტექნოლოგიას (BM25 + FAISS) დოკუმენტების ზუსტი ანალიზისთვის.")

# Sidebar
with st.sidebar:
    st.header("პარამეტრები")
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        api_key = st.text_input("Google API Key", type="password")
    
    uploaded_files = st.file_uploader("ატვირთეთ PDF/TXT", type=["pdf", "txt"], accept_multiple_files=True)
    
    if st.button("ბაზის განახლება", type="primary"):
        if uploaded_files and api_key:
            with st.spinner("მიმდინარეობს დოკუმენტების დამუშავება..."):
                # დროებითი ფაილების შენახვა
                temp_paths = []
                for file in uploaded_files:
                    path = save_uploaded_file(file)
                    if path: temp_paths.append(path)
                
                # დამუშავება
                processor = DocumentProcessor()
                chunks = processor.process_documents(temp_paths)
                
                # ვექტორული ბაზა
                vector_mgr = VectorStoreManager(api_key)
                vector_mgr.create_vector_store(chunks)
                
                # ბოტის ინიციალიზაცია
                bot = GovChatbot(vector_mgr, api_key)
                bot.setup_chain()
                
                st.session_state.chatbot = bot
                st.session_state.ready = True
                
                # გასუფთავება
                for p in temp_paths: os.remove(p)
                st.success(f"✅ დამუშავდა {len(chunks)} ფრაგმენტი!")

# Chat
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if st.session_state.get("ready"):
    for msg in st.session_state.chat_history:
        role = "user" if isinstance(msg, HumanMessage) else "assistant"
        st.chat_message(role).write(msg.content)

    if query := st.chat_input("დასვით კითხვა (მაგ: რა არის მე-5 მუხლი?)"):
        st.chat_message("user").write(query)
        st.session_state.chat_history.append(HumanMessage(content=query))
        
        with st.chat_message("assistant"):
            with st.spinner("ანალიზი..."):
                result = st.session_state.chatbot.get_response(query, st.session_state.chat_history)
                response = result["answer"]
                st.write(response)
                
                # წყაროების ჩვენება
                with st.expander("📚 გამოყენებული წყაროები"):
                    for doc in result["context"]:
                        source = doc.metadata.get('source', 'უცნობი')
                        content = doc.page_content.replace("\n", " ")[:300] + "..."
                        st.markdown(f"**📄 {source}**\n\n> {content}")
                        st.divider()
        
        st.session_state.chat_history.append(AIMessage(content=response))
else:
    st.info("👈 დაიწყეთ მუშაობა დოკუმენტების ატვირთვით.")