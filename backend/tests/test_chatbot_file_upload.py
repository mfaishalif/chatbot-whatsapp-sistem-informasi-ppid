import os
import base64
from langchain_core.messages import HumanMessage
from app.chatbot.graph import chatbot_graph

def create_mock_file_base64(size_kb=50):
    """Create a mock file in base64 format."""
    # Create dummy data
    data = b"MOCK_FILE_DATA" * (size_kb * 1024 // 14)
    return base64.b64encode(data).decode('utf-8')

def test_file_upload_registration():
    print("=== Testing File Upload in Registration Flow ===\n")
    
    # Simulate a session by maintaining state manually
    state = {
        "messages": [],
        "user_id": "test_file_upload",
        "is_active_session": False,
        "last_activity": 0.0,
        "registration_data": None
    }
    
    # Small base64 for testing (simulating a small image)
    small_b64 = create_mock_file_base64(1)  # 1KB
    
    conversation = [
        "Tolong pandu saya registrasi",
        "John Doe",  # Nama
        "1234567890123456",  # NIK
        "Jl. Pahlawan No. 123",  # Alamat
        "john@example.com",  # Email
        "081234567890",  # No HP
        "APBD 2024",  # Rincian
        "Penelitian",  # Tujuan
        "Melihat",  # Cara Memperoleh
        "Email",  # Cara Mendapat
        f"upload:ktp:test_ktp.jpg:{small_b64}",  # KTP Upload
        "skip",  # TOR Upload (optional, skipped)
        "Ya"  # Konfirmasi
    ]
    
    for i, user_input in enumerate(conversation, 1):
        # Truncate for display
        display_input = user_input if len(user_input) < 50 else user_input[:50] + "..."
        print(f"\n[{i}] User: '{display_input}'")
        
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
            
            # Truncate response for display
            if len(last_response) > 200:
                print(f"Bot: {last_response[:200]}...")
            else:
                print(f"Bot: {last_response}")
            
            # Check reg data for file uploads
            reg_data = result.get("registration_data")
            if reg_data and reg_data.get("ktp_file"):
                print(f"✓ KTP File: {reg_data.get('ktp_file')}")
            if reg_data and reg_data.get("tor_file"):
                print(f"✓ TOR File: {reg_data.get('tor_file')}")
                
        except Exception as e:
            print(f"Error: {e}")
            import traceback
            traceback.print_exc()
            break
    
    print("\n=== Test Complete ===")
    print(f"Final state registration_data: {state.get('registration_data')}")

if __name__ == "__main__":
    # Set OLLAMA_HOST
    os.environ["OLLAMA_HOST"] = "http://localhost:11434"
    test_file_upload_registration()
