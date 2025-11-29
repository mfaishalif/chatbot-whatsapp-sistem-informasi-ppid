import os
from langchain_ollama import ChatOllama
from app.chatbot.state import ChatState
from app.chatbot.prompts import INTENT_PROMPT

def intent_classifier(state: ChatState) -> dict:
    """
    Classify the user's intent based on the latest message.
    """
    messages = state['messages']
    if not messages:
        return {"intent": "ambigu"}
        
    last_message = messages[-1]
    content = last_message.content if hasattr(last_message, 'content') else str(last_message)
    
    # Check for active registration session
    if state.get("registration_data"):
        return {"intent": "registration_active"}
    
    # Initialize LLM
    # Use localhost as default for local testing, can be overridden by env var
    ollama_host = os.getenv("OLLAMA_HOST", "http://localhost:11434")
    
    llm = ChatOllama(
        model="llama3.2:latest",
        base_url=ollama_host,
        temperature=0
    )
    
    chain = INTENT_PROMPT | llm
    
    try:
        response = chain.invoke({"message": content})
        intent = response.content.strip().lower()
        
        # Cleanup intent string (remove punctuation if any)
        intent = intent.replace('"', '').replace("'", "").replace(".", "")
        
        # Validate intent
        valid_intents = [
            "basa_basi", "tanya_info", "registrasi_umum", 
            "registrasi_manual", "registrasi_pandu", 
            "partial_data", "ambigu"
        ]
        
        if intent not in valid_intents:
            # Fallback logic
            if ":" in content and ("nama" in content.lower() or "nik" in content.lower()):
                intent = "partial_data"
            else:
                intent = "ambigu"
                
    except Exception as e:
        print(f"Error in intent classification: {e}")
        intent = "ambigu"
            
    return {"intent": intent}
