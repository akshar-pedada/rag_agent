from typing import TypedDict, List, Any, Dict
from langgraph.graph import StateGraph, END
from langchain_google_genai import ChatGoogleGenerativeAI
import os

class RAGState(TypedDict):
    question: str
    user_id: str              # For user isolation
    documents: List[str]      # Retrieved docs as strings
    chat_history: List[str]   # Chat context
    generation: str           # Final response
    metadata: Dict[str, Any]  # Logging metadata
    retrieved_docs_count: int # Monitoring

def create_rag_graph():
    
    def retrieve(state: RAGState):
        from .vectorstore import get_vectorstore
        from .memory import get_chat_history
        
        question = state["question"]
        user_id = state["user_id"]
        
        # Use your existing vectorstore with user filtering
        vectordb = get_vectorstore()
        docs = vectordb.similarity_search(
            question, 
            k=5, 
            filter={"user_id": user_id}
        )
        
        # Get chat history using your existing memory module
        history_rows = get_chat_history(user_id, limit=5)
        chat_lines = [row["message"] for row in history_rows[::-1]]
        
        return {
            "documents": [doc.page_content for doc in docs],
            "chat_history": chat_lines,
            "retrieved_docs_count": len(docs),
            "metadata": {"retrieved_docs": len(docs)}
        }

    def generate(state: RAGState):
        from .prompt_builder import build_prompt
        
        question = state["question"]
        documents = state["documents"]
        chat_history = state["chat_history"]
        
        # Convert strings back to doc objects for your prompt_builder
        doc_objects = [type('obj', (object,), {'page_content': doc}) for doc in documents]
        
        # Use your existing prompt builder
        prompt = build_prompt(question, doc_objects, chat_history)
        
        # Initialize LangChain Google GenAI
        llm = ChatGoogleGenerativeAI(
            model="gemini-2.5-flash",
            google_api_key=os.getenv("GOOGLE_API_KEY"),
            temperature=0.2
        )
        
        response = llm.invoke(prompt)
        
        return {
            "generation": response.content,
            "metadata": {
                **state.get("metadata", {}),
                "model": "gemini-2.5-flash",
                "prompt_length": len(prompt),
                "langchain_integration": True
            }
        }

    # graph
    workflow = StateGraph(RAGState)
    workflow.add_node("retrieve", retrieve)
    workflow.add_node("generate", generate)
    
    # edges
    workflow.set_entry_point("retrieve")
    workflow.add_edge("retrieve", "generate")
    workflow.add_edge("generate", END)
    
    return workflow.compile()
