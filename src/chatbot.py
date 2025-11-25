import re
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.chains import create_history_aware_retriever, create_retrieval_chain
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

class GovChatbot:
    def __init__(self, vector_store_manager, api_key):
        self.vector_store_manager = vector_store_manager
# src/chatbot.py შიგნით:

        # ... __init__ მეთოდში ...
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-2.0-flash", 
            temperature=0.0,
            max_output_tokens=8192, # ✅ ვზრდით გამომავალი ტექსტის ლიმიტს
            google_api_key=api_key
        )
        self.chain = None

    def setup_chain(self):
        retriever = self.vector_store_manager.get_retriever()

        # Context Prompt - მარტივი, რომ ზედმეტი არ "იფანტაზიოროს"
        context_system_prompt = """Reformulate the question to be standalone based on history. 
        If the user asks for a specific Article number, KEEP that number in the query."""
        
        context_prompt = ChatPromptTemplate.from_messages([
            ("system", context_system_prompt),
            MessagesPlaceholder("chat_history"),
            ("human", "{input}"),
        ])
        
        history_aware_retriever = create_history_aware_retriever(
            self.llm, retriever, context_prompt
        )

        qa_system_prompt = """You are a Government Document Assistant. 
        
        CRITICAL INSTRUCTION:
        The user is likely asking about a specific Article (Muxli).
        Look for the tag ###MUXLI_N### in the context below.
        If you find it, quote the text IMMEDIATELY following that tag.
        
        Context:
        {context}"""
        
        qa_prompt = ChatPromptTemplate.from_messages([
            ("system", qa_system_prompt),
            MessagesPlaceholder("chat_history"),
            ("human", "{input}"),
        ])

        question_answer_chain = create_stuff_documents_chain(self.llm, qa_prompt)
        self.chain = create_retrieval_chain(history_aware_retriever, question_answer_chain)

    def get_response(self, question, chat_history):
        if not self.chain:
            raise ValueError("System not initialized.")
        
        # ✅ Client-side Regex Injection
        # ეს გარდაქმნის "მუხლი 5"-ს -> "###MUXLI_5###"
        # ეს სტრინგი მიდის პირდაპირ ExactArticleRetriever-ში
        processed_question = question
        processed_question = re.sub(r'(?:მუხლი|Article|მე-)\s*(\d+)', r'###MUXLI_\1###', processed_question)

        response = self.chain.invoke({
            "input": processed_question,
            "chat_history": chat_history
        })
        return response