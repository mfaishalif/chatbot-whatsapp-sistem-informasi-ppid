import os
import sys
from langchain_core.messages import HumanMessage
from app.chatbot.graph import chatbot_graph

def test_chatbot():
    print("=== Testing Chatbot Core Engine ===\n")
    
    test_inputs = [
        "Halo, selamat pagi",
        "Apa syarat mengajukan permohonan informasi?",
        "Saya mau daftar permohonan",
        "Minta link form pendaftaran",
        "Nama: Budi Santoso, NIK: 1234567890",
        "Siapa bupati bojonegoro?",
        "Video profil bojonegoro"
    ]
    
    for i, user_input in enumerate(test_inputs, 1):
        print(f"\nTest {i}: User Input: '{user_input}'")
        
        # Initialize state
        initial_state = {
            "messages": [HumanMessage(content=user_input)],
            "user_id": "test_user",
            "is_active_session": False,
            "last_activity": 0.0
        }
        
        try:
            # Run graph
            result = chatbot_graph.invoke(initial_state)
            
            # Print results
            intent = result.get("intent")
            messages = result.get("messages")
            last_response = messages[-1].content if messages else "No response"
            
            print(f"Detected Intent: {intent}")
            print(f"Bot Response: {last_response}")
            
            if intent == "rag" and result.get("rag_results"):
                print(f"RAG Sources: {len(result['rag_results'])}")
                
        except Exception as e:
            print(f"Error: {e}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    test_chatbot()
