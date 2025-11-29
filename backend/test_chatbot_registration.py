import os
from langchain_core.messages import HumanMessage, AIMessage
from app.chatbot.graph import chatbot_graph

def test_registration_flow():
    print("=== Testing Chatbot Registration Flow ===\n")
    
    # Simulate a session by maintaining state manually
    state = {
        "messages": [],
        "user_id": "test_user_reg",
        "is_active_session": False,
        "last_activity": 0.0,
        "registration_data": None
    }
    
    conversation = [
        "Tolong pandu saya registrasi",
        "Budi Santoso", # Nama
        "123", # Invalid NIK
        "1234567890123456", # Valid NIK
        "Jl. Sudirman No. 10", # Alamat
        "budi@example.com", # Email
        "081234567890", # No HP
        "Informasi APBD 2024", # Rincian
        "Penelitian", # Tujuan
        "Melihat", # Cara Memperoleh
        "Email", # Cara Mendapat
        "Ya" # Konfirmasi
    ]
    
    for i, user_input in enumerate(conversation, 1):
        print(f"\n[{i}] User: '{user_input}'")
        
        # Add user message to state
        state["messages"].append(HumanMessage(content=user_input))
        
        try:
            # Run graph
            result = chatbot_graph.invoke(state)
            
            # Update state for next turn
            state = result
            
            # Print bot response
            messages = result.get("messages")
            last_response = messages[-1].content
            print(f"Bot: {last_response}")
            
            # Check intent
            print(f"Intent: {result.get('intent')}")
            
            # Check reg data
            reg_data = result.get("registration_data")
            if reg_data:
                print(f"Step: {reg_data.get('step')}")
                
        except Exception as e:
            print(f"Error: {e}")
            import traceback
            traceback.print_exc()
            break

if __name__ == "__main__":
    test_registration_flow()
