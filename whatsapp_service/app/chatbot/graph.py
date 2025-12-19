"""
File: backend/app/chatbot/graph.py
Deskripsi: Definisi Graph LangGraph untuk alur percakapan chatbot.
Mengatur routing antar node (Intent Classifier, RAG, Registrasi, dll).
"""
from langgraph.graph import StateGraph, END
from app.chatbot.state import ChatState
from app.chatbot.nodes.intent import intent_classifier
from app.chatbot.nodes.rag import rag_node
from app.chatbot.nodes.status_check import status_check_node
from app.chatbot.nodes.registration import registration_node
from langchain_core.messages import AIMessage

# --- Simple Nodes ---

def basa_basi_node(state: ChatState) -> dict:
    """Node untuk merespons sapaan atau basa-basi."""
    return {"messages": [AIMessage(content="Hai! 👋 Aku asisten virtual PPID Bojonegoro. Ada yang bisa kubantu soal informasi publik? 😊")]}

def ambigu_node(state: ChatState) -> dict:
    """Node untuk menangani intent yang tidak dikenali atau ambigu."""
    return {"messages": [AIMessage(content="Hmm, aku kurang paham maksudnya nih 🤔\n\nKamu bisa bilang:\n• *Tanya info* - untuk bertanya\n• *Daftar permohonan* - untuk mengajukan permohonan\n• *Cek status* - untuk cek status permohonan")]}
    
def partial_data_node(state: ChatState) -> dict:
    """Node untuk menangani input data parsial di luar konteks registrasi."""
    return {"messages": [AIMessage(content="Sepertinya kamu mau kirim data permohonan ya? 📝\n\nUntuk daftar secara resmi, mulai sesi registrasi dulu dengan ketik: *Daftar permohonan*\n\nAtau mau langsung via web? Klik: ppid.bojonegorokab.go.id/form-permohonan")]}


# ... (existing imports)

# --- Routing Logic ---

def route_intent(state: ChatState):
    """
    Fungsi routing untuk menentukan node selanjutnya berdasarkan intent.
    """
    intent = state.get("intent")
    if intent == "basa_basi":
        return "basa_basi"
    elif intent == "tanya_info":
        return "rag"
    elif intent in ["registrasi_umum", "registrasi_manual", "registrasi_pandu", "registration_active"]:
        return "registration"
    elif intent == "cek_status":
        return "status_check"
    elif intent == "partial_data":
        return "partial_data_handler"
    else:
        return "ambigu_handler"

# --- Graph Definition ---

workflow = StateGraph(ChatState)

# Tambahkan Node
workflow.add_node("intent_classifier", intent_classifier)
workflow.add_node("rag_node", rag_node)
workflow.add_node("registration_node", registration_node)
workflow.add_node("basa_basi_node", basa_basi_node)
workflow.add_node("ambigu_node", ambigu_node)
workflow.add_node("partial_data_node", partial_data_node)
workflow.add_node("status_check_node", status_check_node)

# Set Entry Point
workflow.set_entry_point("intent_classifier")

# Tambahkan Conditional Edges (Percabangan)
workflow.add_conditional_edges(
    "intent_classifier",
    route_intent,
    {
        "basa_basi": "basa_basi_node",
        "rag": "rag_node",
        "registration": "registration_node",
        "status_check": "status_check_node",
        "partial_data_handler": "partial_data_node",
        "ambigu_handler": "ambigu_node"
    }
)

# Tambahkan Edges ke END (Selesai)
workflow.add_edge("rag_node", END)
workflow.add_edge("registration_node", END)
workflow.add_edge("basa_basi_node", END)
workflow.add_edge("ambigu_node", END)
workflow.add_edge("partial_data_node", END)
workflow.add_edge("status_check_node", END)

# Compile Graph
chatbot_graph = workflow.compile()
