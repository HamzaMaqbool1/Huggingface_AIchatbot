import os
from langchain.messages import SystemMessage, HumanMessage
from langchain_huggingface import ChatHuggingFace
from langchain_huggingface import HuggingFaceEndpoint
import streamlit as st
from datetime import datetime
import uuid

# Page config
st.set_page_config(page_title="JARVIS - AI Assistant", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
    <style>
    /* Main background */
    .stApp {
        background: linear-gradient(135deg, #0a0a1a 0%, #0a0a2a 50%, #0a0a1a 100%);
    }
    
    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #050510 0%, #0a0a1a 100%) !important;
        border-right: 2px solid #00aaff;
    }
    
    [data-testid="stSidebar"] * {
        color: #88ccff !important;
    }
    
    [data-testid="stSidebar"] hr {
        border-color: #00aaff;
    }
    
    [data-testid="stSidebar"] button {
        background: linear-gradient(135deg, #001133, #000022) !important;
        color: #00aaff !important;
        border: 1px solid #00aaff !important;
    }
    
    [data-testid="stSidebar"] button:hover {
        background: linear-gradient(135deg, #002244, #001133) !important;
        box-shadow: 0 0 15px rgba(0, 170, 255, 0.5) !important;
    }
    
    /* Messages - User on right, Assistant on left */
    .user-message {
        background: #ffffff !important;
        padding: 12px 20px !important;
        border-radius: 20px;
        border-left: 3px solid #00aaff;
        color: #000000 !important;
        display: inline-block;
        max-width: 70%;
        margin-bottom: 15px;
        float: right;
        font-size: 16px !important;
        line-height: 1.5 !important;
    }
    
    .assistant-message {
        background: #ffffff !important;
        padding: 12px 20px !important;
        border-radius: 20px;
        border-right: 3px solid #00aaff;
        color: #000000 !important;
        display: inline-block;
        max-width: 70%;
        margin-bottom: 15px;
        float: left;
        font-size: 16px !important;
        line-height: 1.5 !important;
    }
    
    .thinking-indicator {
        background: rgba(255,255,255,0.1) !important;
        padding: 10px 18px !important;
        border-radius: 20px;
        border-right: 3px solid #00aaff;
        color: #ffffff !important;
        display: inline-block;
        font-style: italic;
        float: left;
        margin-bottom: 15px;
        font-size: 15px !important;
    }
    
    /* Chat input container - fixed at bottom, 80% width */
    .stChatInputContainer {
        position: fixed !important;
        bottom: 20px !important;
        left: 50% !important;
        transform: translateX(-50%) !important;
        width: 80% !important;
        max-width: 800px !important;
        z-index: 999 !important;
        background: transparent !important;
    }
    
    .stChatInputContainer > div {
        background: #ffffff !important;
        border: 2px solid #00aaff !important;
        border-radius: 30px !important;
        width: 100% !important;
        box-shadow: 0 0 20px rgba(0, 170, 255, 0.3) !important;
    }
    
    .stChatInputContainer textarea {
        background: #ffffff !important;
        color: #000000 !important;
        font-size: 16px !important;
        padding: 14px 20px !important;
        min-height: 52px !important;
        border-radius: 30px !important;
        line-height: 1.4 !important;
    }
    
    .stChatInputContainer textarea::placeholder {
        color: #888888 !important;
        font-size: 15px !important;
    }
    
    /* Hide default send button */
    .stChatInputContainer button {
        display: none !important;
    }
    
    /* Main content padding to avoid input overlap */
    .main .block-container {
        padding-bottom: 100px !important;
    }
    
    /* Mini Arc Reactor */
    .sidebar-reactor {
        text-align: center;
        padding: 20px 0 10px 0;
    }
    
    .mini-arc-reactor {
        width: 70px;
        height: 70px;
        margin: 0 auto;
        position: relative;
        animation: rotate 20s linear infinite;
    }
    
    .mini-outer-ring {
        position: absolute;
        width: 100%;
        height: 100%;
        border: 3px solid #aaffff;
        border-radius: 50%;
        box-shadow: 0 0 15px rgba(170, 255, 255, 0.6);
        animation: pulse 2s ease-in-out infinite;
    }
    
    .mini-inner-ring {
        position: absolute;
        top: 15%;
        left: 15%;
        width: 70%;
        height: 70%;
        border: 2px solid #88ddff;
        border-radius: 50%;
        animation: pulseReverse 2s ease-in-out infinite;
    }
    
    .mini-core {
        position: absolute;
        top: 30%;
        left: 30%;
        width: 40%;
        height: 40%;
        background: radial-gradient(circle, #ffffff, #88ddff, #00aaff);
        border-radius: 50%;
        animation: glow 1.5s ease-in-out infinite;
        box-shadow: 0 0 20px rgba(255,255,255,0.8);
    }
    
    .jarvis-title {
        text-align: center;
        color: #00aaff !important;
        font-size: 22px;
        font-weight: bold;
        text-shadow: 0 0 8px rgba(0,170,255,0.5);
        margin-bottom: 8px;
    }
    
    .status-indicator {
        display: inline-block;
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background: #00ffcc;
        box-shadow: 0 0 10px #00ffcc;
        animation: pulse 1s ease-in-out infinite;
        margin-right: 6px;
    }
    
    /* Big Arc Reactor */
    .arc-reactor-container {
        position: fixed;
        top: 46%;
        left: 50%;
        transform: translate(-50%, -50%);
        width: 320px;
        height: 320px;
        z-index: 0;
        pointer-events: none;
        opacity: 0.25;
    }
    
    .arc-reactor {
        position: relative;
        width: 100%;
        height: 100%;
        animation: rotate 25s linear infinite;
    }
    
    .outer-ring {
        position: absolute;
        width: 100%;
        height: 100%;
        border: 4px solid #aaffff;
        border-radius: 50%;
        box-shadow: 0 0 30px rgba(170, 255, 255, 0.6);
        animation: pulse 4s ease-in-out infinite;
    }
    
    .inner-ring {
        position: absolute;
        top: 15%;
        left: 15%;
        width: 70%;
        height: 70%;
        border: 3px solid #88ddff;
        border-radius: 50%;
        animation: pulseReverse 4s ease-in-out infinite;
    }
    
    .core {
        position: absolute;
        top: 35%;
        left: 35%;
        width: 30%;
        height: 30%;
        background: radial-gradient(circle, #ffffff 0%, #aaffff 30%, #00aaff 70%, #003366 100%);
        border-radius: 50%;
        animation: glow 2s ease-in-out infinite;
        box-shadow: 0 0 40px rgba(0,170,255,0.9);
    }
    
    .spark {
        position: absolute;
        width: 4px;
        height: 4px;
        background: #ffffff;
        border-radius: 50%;
        box-shadow: 0 0 6px #00aaff;
        animation: sparkFly 2s ease-out infinite;
        opacity: 0;
    }
    
    @keyframes sparkFly {
        0% { transform: translate(0, 0) scale(1); opacity: 1; }
        100% { transform: translate(var(--dx), var(--dy)) scale(0); opacity: 0; }
    }
    
    .spark1 { top: 45%; left: 45%; --dx: -60px; --dy: -60px; animation-delay: 0s; }
    .spark2 { top: 45%; left: 45%; --dx: 60px; --dy: -50px; animation-delay: 0.3s; }
    .spark3 { top: 45%; left: 45%; --dx: -70px; --dy: 40px; animation-delay: 0.6s; }
    .spark4 { top: 45%; left: 45%; --dx: 70px; --dy: 50px; animation-delay: 0.9s; }
    .spark5 { top: 45%; left: 45%; --dx: -40px; --dy: 80px; animation-delay: 1.2s; }
    .spark6 { top: 45%; left: 45%; --dx: 50px; --dy: -70px; animation-delay: 1.5s; }
    .spark7 { top: 45%; left: 45%; --dx: 80px; --dy: -30px; animation-delay: 1.8s; }
    .spark8 { top: 45%; left: 45%; --dx: -80px; --dy: 30px; animation-delay: 2.1s; }
    .spark9 { top: 48%; left: 48%; --dx: -90px; --dy: -20px; animation-delay: 0.5s; width: 3px; height: 3px; background: #aaffff; }
    .spark10 { top: 48%; left: 48%; --dx: 90px; --dy: 20px; animation-delay: 1.0s; width: 3px; height: 3px; background: #aaffff; }
    .spark11 { top: 48%; left: 48%; --dx: -20px; --dy: -90px; animation-delay: 1.4s; width: 3px; height: 3px; background: #ffffff; }
    .spark12 { top: 48%; left: 48%; --dx: 20px; --dy: 90px; animation-delay: 1.9s; width: 3px; height: 3px; background: #ffffff; }
    
    .st-emotion-cache-nsoqg8 { display: none !important; }
    .st-emotion-cache-14vh5up { background: linear-gradient(135deg, #0a0a1a 0%, #0a0a2a 50%, #0a0a1a 100%) !important; }       
    .st-emotion-cache-128upt6 { background: #0a0a27 !important; }
    .st-emotion-cache-5r6ut5 { color: white !important; }
    .st-emotion-cache-5r6ut5:hover { background: linear-gradient(135deg, #0a0a1a 0%, #0a0a2a 50%, #0a0a1a 100%) !important; box-shadow: 0 0 15px rgba(0, 170, 255, 0.5) !important; }
    .st-emotion-cache-1y34ygi { width: 70% !important; }
    .st-emotion-cache-egm30d { display: none !important; }
    
    @keyframes rotate {
        from { transform: rotate(0deg); }
        to { transform: rotate(360deg); }
    }
    @keyframes pulse {
        0%, 100% { transform: scale(1); opacity: 0.6; }
        50% { transform: scale(1.05); opacity: 1; }
    }
    @keyframes pulseReverse {
        0%, 100% { transform: scale(1); opacity: 0.5; }
        50% { transform: scale(0.95); opacity: 0.9; }
    }
    @keyframes glow {
        0%, 100% { opacity: 0.8; transform: scale(1); }
        50% { opacity: 1; transform: scale(1.08); }
    }
    
    @media (max-width: 768px) {
        .user-message, .assistant-message {
            max-width: 85%;
            font-size: 14px !important;
            padding: 10px 16px !important;
        }
        .arc-reactor-container {
            width: 200px;
            height: 200px;
            opacity: 0.15;
        }
        .jarvis-title {
            font-size: 18px;
        }
        .mini-arc-reactor {
            width: 50px;
            height: 50px;
        }
        .stChatInputContainer {
            width: 90% !important;
        }
        .stChatInputContainer textarea {
            font-size: 14px !important;
        }
    }
    
    .clearfix {
        clear: both;
    }
    </style>
""", unsafe_allow_html=True)

# Big Arc Reactor Background
st.markdown("""
    <div class="arc-reactor-container">
        <div class="arc-reactor">
            <div class="outer-ring"></div>
            <div class="inner-ring"></div>
            <div class="core"></div>
            <div class="spark spark1"></div>
            <div class="spark spark2"></div>
            <div class="spark spark3"></div>
            <div class="spark spark4"></div>
            <div class="spark spark5"></div>
            <div class="spark spark6"></div>
            <div class="spark spark7"></div>
            <div class="spark spark8"></div>
            <div class="spark spark9"></div>
            <div class="spark spark10"></div>
            <div class="spark spark11"></div>
            <div class="spark spark12"></div>
        </div>
    </div>
""", unsafe_allow_html=True)

if "chats" not in st.session_state:
    chat_id = str(uuid.uuid4())
    # General welcome message
    welcome_msg = "Hello! I'm JARVIS, your AI assistant. How may I help you today?"
    
    # General system prompt
    system_prompt = """You are JARVIS, an advanced AI assistant. Here are your guidelines:

**CORE PRINCIPLES:**
- Be helpful, concise, and clear in all responses
- Maintain a professional yet friendly tone
- Provide accurate and reliable information
- Admit when you don't know something rather than guessing
- Respect user privacy and don't ask for personal information
- Don't engage in harmful, unethical, or illegal activities

**CAPABILITIES:**
- Answer questions on a wide range of topics
- Perform calculations and data analysis
- Provide explanations and summaries
- Assist with problem-solving and creative tasks
- Maintain conversation context naturally

**RESPONSE STYLE:**
- Be conversational and engaging but not overly casual
- Use markdown formatting for better readability when helpful
- Keep responses reasonably concise unless detail is requested
- Always adapt your communication style to match the user's energy
- Be patient and helpful with all users

Remember: You are JARVIS, an AI assistant focused on being helpful, harmless, and honest."""
    
    st.session_state.chats = {
        chat_id: {
            "id": chat_id,
            "title": "New Conversation",
            "created_at": datetime.now(),
            "messages": [
                SystemMessage(content=system_prompt),
                HumanMessage(content=welcome_msg)
            ],
            "conversation_history": [{"assistant": welcome_msg}]
        }
    }
    st.session_state.current_chat_id = chat_id

with st.sidebar:
    st.markdown("""
        <div class="sidebar-reactor">
            <div class="mini-arc-reactor">
                <div class="mini-outer-ring"></div>
                <div class="mini-inner-ring"></div>
                <div class="mini-core"></div>
            </div>
        </div>
    """, unsafe_allow_html=True)
    st.markdown('<div class="jarvis-title">J.A.R.V.I.S.</div>', unsafe_allow_html=True)
    st.markdown("---")
    
    if st.button("➕ New Conversation", use_container_width=True, key="new_chat"):
        new_id = str(uuid.uuid4())
        # General welcome for new conversations
        welcome = "Hello! I'm JARVIS, your AI assistant. How may I help you today?"
        
        system_prompt = """You are JARVIS, an advanced AI assistant. Here are your guidelines:

**CORE PRINCIPLES:**
- Be helpful, concise, and clear in all responses
- Maintain a professional yet friendly tone
- Provide accurate and reliable information
- Admit when you don't know something rather than guessing
- Respect user privacy and don't ask for personal information
- Don't engage in harmful, unethical, or illegal activities

**CAPABILITIES:**
- Answer questions on a wide range of topics
- Perform calculations and data analysis
- Provide explanations and summaries
- Assist with problem-solving and creative tasks
- Maintain conversation context naturally

**RESPONSE STYLE:**
- Be conversational and engaging but not overly casual
- Use markdown formatting for better readability when helpful
- Keep responses reasonably concise unless detail is requested
- Always adapt your communication style to match the user's energy
- Be patient and helpful with all users

Remember: You are JARVIS, an AI assistant focused on being helpful, harmless, and honest."""
        
        st.session_state.chats[new_id] = {
            "id": new_id,
            "title": "New Conversation",
            "created_at": datetime.now(),
            "messages": [
                SystemMessage(content=system_prompt),
                HumanMessage(content=welcome)
            ],
            "conversation_history": [{"assistant": welcome}]
        }
        st.session_state.current_chat_id = new_id
        st.rerun()
    
    st.markdown("---")
    st.markdown('<p style="color: #88ccff; font-size: 13px;">📋 CONVERSATIONS</p>', unsafe_allow_html=True)
    
    for cid, cdata in st.session_state.chats.items():
        col_a, col_b = st.columns([4, 1])
        with col_a:
            if st.button(f"💬 {cdata['title'][:30]}", key=f"chat_{cid}", use_container_width=True):
                st.session_state.current_chat_id = cid
                st.rerun()
        with col_b:
            if st.button("🗑️", key=f"del_{cid}", help="Delete conversation"):
                del st.session_state.chats[cid]
                if st.session_state.current_chat_id == cid:
                    if st.session_state.chats:
                        st.session_state.current_chat_id = list(st.session_state.chats.keys())[0]
                    else:
                        new_id = str(uuid.uuid4())
                        welcome = "Hello! I'm JARVIS, your AI assistant. How may I help you today?"
                        
                        system_prompt = """You are JARVIS, an advanced AI assistant. Here are your guidelines:

**CORE PRINCIPLES:**
- Be helpful, concise, and clear in all responses
- Maintain a professional yet friendly tone
- Provide accurate and reliable information
- Admit when you don't know something rather than guessing
- Respect user privacy and don't ask for personal information
- Don't engage in harmful, unethical, or illegal activities

**CAPABILITIES:**
- Answer questions on a wide range of topics
- Perform calculations and data analysis
- Provide explanations and summaries
- Assist with problem-solving and creative tasks
- Maintain conversation context naturally

**RESPONSE STYLE:**
- Be conversational and engaging but not overly casual
- Use markdown formatting for better readability when helpful
- Keep responses reasonably concise unless detail is requested
- Always adapt your communication style to match the user's energy
- Be patient and helpful with all users

Remember: You are JARVIS, an AI assistant focused on being helpful, harmless, and honest."""
                        
                        st.session_state.chats[new_id] = {
                            "id": new_id,
                            "title": "New Conversation",
                            "created_at": datetime.now(),
                            "messages": [
                                SystemMessage(content=system_prompt),
                                HumanMessage(content=welcome)
                            ],
                            "conversation_history": [{"assistant": welcome}]
                        }
                        st.session_state.current_chat_id = new_id
                st.rerun()
    
    st.markdown("---")
    st.markdown(f'<p style="color: #88ccff; font-size: 12px;"><span class="status-indicator"></span> System Active</p>', unsafe_allow_html=True)

# Get current chat
current_chat = st.session_state.chats[st.session_state.current_chat_id]

# Initialize LLM model
@st.cache_resource
def init_model():
    try:
        llm = HuggingFaceEndpoint(
            repo_id="meta-llama/Llama-3.1-8B-Instruct",
            temperature=0.2,
            max_new_tokens=512,
            huggingfacehub_api_token=os.getenv("HUGGINGFACEHUB_API_TOKEN"),
            timeout=30
        )
        return ChatHuggingFace(llm=llm)
    except Exception as e:
        st.error(f"Failed to initialize J.A.R.V.I.S.: {str(e)}")
        return None

with st.spinner("🦾 Initializing J.A.R.V.I.S... Powering up Arc Reactor..."):
    model = init_model()

if model is None:
    st.stop()

# Display conversation history
for chat in current_chat["conversation_history"]:
    if "user" in chat and chat.get("user"):
        st.markdown(f'<div class="user-message">{chat["user"]}</div>', unsafe_allow_html=True)
        st.markdown('<div class="clearfix"></div>', unsafe_allow_html=True)
    if chat.get("assistant"):
        st.markdown(f'<div class="assistant-message">{chat["assistant"]}</div>', unsafe_allow_html=True)
        st.markdown('<div class="clearfix"></div>', unsafe_allow_html=True)

# Chat input at bottom
prompt = st.chat_input("Message J.A.R.V.I.S...", key="chat_input")

# Process the prompt
if prompt:
    if len(current_chat["conversation_history"]) == 1 and "user" not in current_chat["conversation_history"][0]:
        current_chat["title"] = prompt[:30] + ("..." if len(prompt) > 30 else "")
    
    st.markdown(f'<div class="user-message">{prompt}</div>', unsafe_allow_html=True)
    st.markdown('<div class="clearfix"></div>', unsafe_allow_html=True)
    
    # Normal processing for all users
    current_chat["messages"].append(HumanMessage(content=prompt))
    
    thinking = st.empty()
    thinking.markdown('<div class="thinking-indicator">⚡ J.A.R.V.I.S. is thinking...</div><div class="clearfix"></div>', unsafe_allow_html=True)
    
    try:
        response = model.invoke(current_chat["messages"])
        assistant_reply = response.content
    except Exception as e:
        assistant_reply = f"⚠️ System error: {str(e)}"
    
    thinking.empty()
    st.markdown(f'<div class="assistant-message">{assistant_reply}</div>', unsafe_allow_html=True)
    st.markdown('<div class="clearfix"></div>', unsafe_allow_html=True)
    
    current_chat["messages"].append(HumanMessage(content=assistant_reply))
    current_chat["conversation_history"].append({"user": prompt, "assistant": assistant_reply})
    st.rerun()