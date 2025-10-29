from flask import Flask, request, jsonify
from flask_cors import CORS
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnablePassthrough, RunnableParallel
from langchain_core.output_parsers import StrOutputParser
from langchain_groq import ChatGroq
from langchain_core.messages import ChatMessageHistory
import os
import json
import pathlib
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "*"}})

# Globals
vectorstore = None
qa_chain = None
chat_histories = {}

FAISS_INDEX_PATH = "faiss_index"
DATA_JSON_PATH = pathlib.Path(__file__).parent / "data_for_chatbot.json"
GROQ_API_KEY = os.getenv('GROQ_API_KEY')

# Helper: Load Vendor JSON
def load_json_data():
    try:
        with open(DATA_JSON_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        print(f"[⚠] Error loading data_for_chatbot.json: {e}")
        return {}

def get_vendor_by_id(vendor_id):
    """Return a vendor dict if found."""
    data = load_json_data()
    vendor_id = vendor_id.strip().upper()
    for v in data.get("vendors", []):
        if v.get("_id", "").upper() == vendor_id:
            return v
    return None

def get_vendor_related(vendor_id, key):
    """Get vendor's services, bookings, etc."""
    data = load_json_data()
    vendor_id = vendor_id.strip().upper()
    return [item for item in data.get(key, []) if item.get("vendor_id", "").upper() == vendor_id]

# Initialize RAG for normal users
def initialize_rag_pipeline():
    """Prepare FAISS and Groq LLM for chatbot responses."""
    global vectorstore, qa_chain
    try:
        print("🔹 Initializing RAG pipeline...")
        embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

        if os.path.exists(FAISS_INDEX_PATH):
            print("📁 Loading existing FAISS index...")
            vectorstore = FAISS.load_local(FAISS_INDEX_PATH, embeddings, allow_dangerous_deserialization=True)
        else:
            print("⚠ FAISS index not found. Skipping RAG initialization.")
            return False

        llm = ChatGroq(
            api_key=GROQ_API_KEY,
            model_name="mixtral-8x7b-32768",
            temperature=0.3
        )

        prompt = PromptTemplate(
            template="""You are a friendly wedding planner assistant 🤵👰.
Use the context below to answer clearly and neatly.

Context:
{context}

Question:
{question}

Answer in a helpful, structured tone with emojis and bullet points.""",
            input_variables=["context", "question"]
        )

        retriever = vectorstore.as_retriever(search_kwargs={"k": 5})
        
        def format_docs(docs):
            return "\n\n".join(doc.page_content for doc in docs)

        # Create the RAG chain
        qa_chain = (
            RunnableParallel(
                {"context": lambda x: retriever.get_relevant_documents(x["question"]) | format_docs, 
                 "question": lambda x: x["question"]}
            )
            | prompt
            | llm
            | StrOutputParser()
        )
        print("✅ RAG pipeline ready!")
        return True
    except Exception as e:
        print(f"[⚠] RAG Initialization Error: {e}")
        return False

# Chat API
@app.route("/api/chat", methods=["POST"])
def chat():
    """RAG chatbot for normal users + vendor ID direct access."""
    try:
        data = request.get_json()
        question = data.get("question", "").strip()
        session_id = data.get("session_id", "default")

        if not question:
            return jsonify({"error": "Question is required"}), 400

        # Handle direct vendor ID queries
        if question.upper().startswith("VND"):
            vendor_id = question.upper()
            vendor = get_vendor_by_id(vendor_id)
            if not vendor:
                return jsonify({
                    "answer": f"⚠️ No vendor found with ID '{vendor_id}'. Please check again."
                })

            # Fetch vendor-related info
            services = get_vendor_related(vendor_id, "services")
            bookings = get_vendor_related(vendor_id, "bookings")
            accepted = get_vendor_related(vendor_id, "accepted")
            calendar = get_vendor_related(vendor_id, "calendar")

            # Include service prices in the response
            if services:
                service_details = "\n".join([
                    f"🔹 {s.get('name', 'Unknown Service')} — 💰 {s.get('price', 'N/A')}"
                    for s in services
                ])
            else:
                service_details = "No services found for this vendor."

            # Structured vendor info response
            vendor_reply = f"""
🎉 Hello there, lovely couple! 🤵👰 I'm thrilled to help you with your wedding planning query!

Here are the details for **{vendor.get('name', 'Unknown Vendor')}**:

📍 **Contact Person:** {vendor.get('name', 'N/A')}
📧 **Email:** {vendor.get('email', 'N/A')}
📞 **Phone:** N/A
💰 **Price Range:** N/A

📸 **Services & Prices:**
{service_details}

📅 **Bookings:** {len(bookings)} | ✅ **Accepted Orders:** {len(accepted)} | 📆 **Calendar Entries:** {len(calendar)}

Would you like me to show more details about their bookings or calendar? 😊
"""
            return jsonify({"answer": vendor_reply, "session_id": session_id})

        # Handle general chat with RAG
        if not qa_chain:
            return jsonify({"error": "RAG not initialized"}), 500

        if session_id not in chat_histories:
            chat_histories[session_id] = ChatMessageHistory()

        result = qa_chain.invoke({
            "question": question,
            "chat_history": chat_histories[session_id].messages if session_id in chat_histories else []
        })

        chat_histories[session_id].add_user_message(question)
        chat_histories[session_id].add_ai_message(result)

        return jsonify({"answer": result, "session_id": session_id})

    except Exception as e:
        print(f"[⚠] Chat error: {e}")
        return jsonify({"error": str(e)}), 500

# Vendor APIs
@app.route("/api/vendor/<vendor_id>", methods=["GET"])
def vendor_full(vendor_id):
    vendor = get_vendor_by_id(vendor_id)
    if not vendor:
        return jsonify({"error": f"No vendor found with ID '{vendor_id}'"}), 404

    result = {
        "vendor": vendor,
        "services": get_vendor_related(vendor_id, "services"),
        "bookings": get_vendor_related(vendor_id, "bookings"),
        "accepted": get_vendor_related(vendor_id, "accepted"),
        "calendar": get_vendor_related(vendor_id, "calendar")
    }

    print(f"✅ Vendor {vendor_id} data retrieved successfully.")
    return jsonify(result)

# Health Check
@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "rag_initialized": vectorstore is not None})

# Run App
if __name__ == "__main__":
    print("🚀 Starting Wedding Vendor Chatbot API...")
    rag_ready = initialize_rag_pipeline()
    if rag_ready:
        print("✅ Server ready for normal users + vendor access!")
    else:
        print("⚠ Running without RAG (vendor APIs still active).")
    app.run(host="0.0.0.0", port=5000, debug=True)