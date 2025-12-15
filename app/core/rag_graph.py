from typing import TypedDict, List, Any
from langgraph.graph import StateGraph, END

class RAGState(TypedDict):
    question: str
    documents: List[str]
    generation: str

def create_rag_graph(retriever, llm):
    
    def retrieve(state: RAGState):
        question = state["question"]
        # Handle both LangChain retrievers and VectorStores
        if hasattr(retriever, "invoke"):
            docs = retriever.invoke(question)
        elif hasattr(retriever, "similarity_search"):
            docs = retriever.similarity_search(question)
        else:
            raise ValueError("Retriever must have invoke or similarity_search method")
            
        return {"documents": [doc.page_content for doc in docs]}

    def generate(state: RAGState):
        question = state["question"]
        documents = state["documents"]
        
        # Construct prompt
        context = "\n".join(documents)
        prompt = f"Use the following context to answer the question:\n\n{context}\n\nQuestion: {question}"
        
        response = llm.invoke(prompt)
        # Handle different response types (str or message)
        content = response.content if hasattr(response, "content") else str(response)
        
        return {"generation": content}

    # Define the graph
    workflow = StateGraph(RAGState)
    workflow.add_node("retrieve", retrieve)
    workflow.add_node("generate", generate)
    
    # Define edges
    workflow.set_entry_point("retrieve")
    workflow.add_edge("retrieve", "generate")
    workflow.add_edge("generate", END)
    
    # Compile
    return workflow.compile()
