from typing import TypedDict, List, Optional, Annotated, Dict, Any
from langgraph.graph.message import add_messages

class RegistrationData(TypedDict):
    nama: Optional[str]
    nik: Optional[str]
    alamat: Optional[str]
    email: Optional[str]
    no_hp: Optional[str]
    rincian_informasi: Optional[str]
    tujuan_penggunaan: Optional[str]
    cara_memperoleh: Optional[str]
    cara_mendapat: Optional[str]
    ktp_file: Optional[str]  # File path after upload
    tor_file: Optional[str]  # File path after upload (optional)
    step: int  # Current question index (0 to 10)

class ChatState(TypedDict):
    # Messages history
    messages: Annotated[List[dict], add_messages]
    
    # User identification
    user_id: str
    
    # Conversation flow control
    intent: Optional[str]
    
    # Registration state
    registration_data: Optional[RegistrationData]
    is_active_session: bool
    last_activity: float
    
    # RAG context
    rag_results: Optional[List[Dict[str, Any]]]
