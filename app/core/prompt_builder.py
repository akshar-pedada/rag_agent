def build_prompt(user_query, retrieved_docs, chat_history):
    last_few = "\n".join(chat_history[-3:]) if chat_history else ""
    context = "\n\n".join([doc.page_content for doc in retrieved_docs])
    return f"{last_few}\n\nContext:\n{context}\n\nUser: {user_query}\nAI:"
