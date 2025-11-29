from langgraph.graph import StateGraph, END
from app.chatbot.state import ChatState
from app.chatbot.nodes.intent import intent_classifier
from app.chatbot.nodes.rag import rag_node
from app.chatbot.nodes.registration import registration_node
from langchain_core.messages import AIMessage

# --- Simple Nodes ---

def basa_basi_node(state: ChatState) -> dict:
    return {"messages": [AIMessage(content="Halo! Saya adalah asisten virtual PPID Bojonegoro, siap membantu Anda terkait akses informasi publik. Ada yang bisa saya bantu?")]}

def ambigu_node(state: ChatState) -> dict:
    return {"messages": [AIMessage(content="Maaf, saya kurang mengerti maksud Anda. Bisa tolong perjelas permintaan Anda?")]}
    
def partial_data_node(state: ChatState) -> dict:
    return {"messages": [AIMessage(content="Saya mendeteksi Anda mengirimkan data yang mirip dengan formulir permohonan. Untuk mendaftar secara resmi, Anda harus memulai sesi registrasi terlebih dahulu.\n\nApakah Anda ingin mengisi formulir online secara manual atau ingin saya pandu melalui chat ini?")]}

# --- Routing Logic ---

def route_intent(state: ChatState):
    intent = state.get("intent")
    if intent == "basa_basi":
        return "basa_basi"
    elif intent == "tanya_info":
        return "rag"
    elif intent in ["registrasi_umum", "registrasi_manual", "registrasi_pandu", "registration_active"]:
        return "registration"
    elif intent == "partial_data":
        return "partial_data_handler"
    else:
        return "ambigu_handler"

# --- Graph Definition ---

workflow = StateGraph(ChatState)

# Add Nodes
workflow.add_node("intent_classifier", intent_classifier)
workflow.add_node("rag_node", rag_node)
workflow.add_node("registration_node", registration_node)
workflow.add_node("basa_basi_node", basa_basi_node)
workflow.add_node("ambigu_node", ambigu_node)
workflow.add_node("partial_data_node", partial_data_node)

# Set Entry Point
workflow.set_entry_point("intent_classifier")

# Add Conditional Edges
workflow.add_conditional_edges(
    "intent_classifier",
    route_intent,
    {
        "basa_basi": "basa_basi_node",
        "rag": "rag_node",
        "registration": "registration_node",
        "partial_data_handler": "partial_data_node",
        "ambigu_handler": "ambigu_node"
    }
)

# Add Edges to END
workflow.add_edge("rag_node", END)
workflow.add_edge("registration_node", END)
workflow.add_edge("basa_basi_node", END)
workflow.add_edge("ambigu_node", END)
workflow.add_edge("partial_data_node", END)

# Compile Graph
chatbot_graph = workflow.compile()
