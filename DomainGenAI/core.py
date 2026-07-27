import os
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.prompts import ChatPromptTemplate
from langchain_classic.chains.combine_documents import create_stuff_documents_chain
from langchain_classic.chains import create_retrieval_chain

class FinanceRAG:
    def __init__(self):
        self.vector_store = None
        
    def process_pdfs(self, file_paths, api_key):
        os.environ["GOOGLE_API_KEY"] = api_key
        docs = []
        for path in file_paths:
            loader = PyPDFLoader(path)
            docs.extend(loader.load())
            
        if not docs:
            return False, "Error: No text found in PDFs."
            
        splitter = RecursiveCharacterTextSplitter(chunk_size=5000, chunk_overlap=500)
        splits = splitter.split_documents(docs)
        
        if not splits:
            return False, "Error: Chunks were empty."
            
        embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")
        
        if self.vector_store is None:
            self.vector_store = FAISS.from_documents(splits, embeddings)
        else:
            self.vector_store.add_documents(splits)
            
        return True, "Financial documents processed securely!"

    def ask_question(self, question, api_key):
        if not api_key:
            return "System Error: Please provide a Gemini API key."
        if not self.vector_store:
            return "System Error: Please upload financial PDFs first."
            
        os.environ["GOOGLE_API_KEY"] = api_key
        llm = ChatGoogleGenerativeAI(model="gemini-2.0-flash")
        
        # DOMAIN SPECIFIC PROMPT: Forcing the AI into a strict Financial Analyst role
        prompt_template = ChatPromptTemplate.from_template("""
        You are a senior financial analyst and compliance expert. Your task is to extract, summarize, and analyze financial data based strictly on the provided documents.
        
        Rules:
        1. Only answer using the context provided below.
        2. If the user asks a question unrelated to finance, economics, or the provided documents, you must strictly reply: "I am a specialized financial assistant and can only answer questions related to the provided financial documents."
        3. Maintain a highly professional, objective, and analytical tone.
        
        Context:
        {context}
        
        Question: {input}
        """)
        
        document_chain = create_stuff_documents_chain(llm, prompt_template)
        retriever = self.vector_store.as_retriever(search_kwargs={"k": 2}) 
        retrieval_chain = create_retrieval_chain(retriever, document_chain)
        
        try:
            response = retrieval_chain.invoke({"input": question})
            return response["answer"]
        except Exception as e:
            return f"API Limit Reached or Error: {str(e)}"