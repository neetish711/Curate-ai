"""
CurateAI - AI-powered agentic commerce app
Social chat styled like Instagram DMs + Claude agent brain
"""

import streamlit as st
import os
from dotenv import load_dotenv
from agent import run_agent, get_active_llm_info
from config import get_active_provider, list_enabled_providers, get_provider_info

# Load environment variables
load_dotenv()

# Streamlit config
st.set_page_config(
    page_title="CurateAI",
    page_icon="🛍️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS for Instagram DM-like style
st.markdown("""
<style>
    /* Main app styling */
    body {
        background-color: #000;
        color: #fff;
    }
    
    .stApp {
        background-color: #000;
        color: #fff;
    }
    
    /* Header */
    .header-container {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 20px;
        border-radius: 12px;
        margin-bottom: 20px;
        text-align: center;
    }
    
    .header-title {
        font-size: 28px;
        font-weight: 700;
        color: white;
        margin: 0;
    }
    
    .header-subtitle {
        font-size: 12px;
        color: rgba(255, 255, 255, 0.8);
        margin-top: 5px;
    }
    
    /* Chat messages container */
    .chat-container {
        display: flex;
        flex-direction: column;
        gap: 10px;
        margin-bottom: 20px;
    }
    
    /* Message styles */
    .user-message {
        background-color: #667eea;
        color: white;
        padding: 12px 16px;
        border-radius: 18px;
        margin-left: auto;
        max-width: 70%;
        word-wrap: break-word;
        text-align: left;
    }
    
    .bot-message {
        background-color: #262626;
        color: #fff;
        padding: 12px 16px;
        border-radius: 18px;
        margin-right: auto;
        max-width: 70%;
        word-wrap: break-word;
        border: 1px solid #404040;
    }
    
    /* Input styling */
    .input-area {
        position: fixed;
        bottom: 0;
        left: 0;
        right: 0;
        background-color: #000;
        border-top: 1px solid #262626;
        padding: 16px;
    }
    
    /* Product cards */
    .product-card {
        background: #1a1a1a;
        border: 1px solid #262626;
        border-radius: 12px;
        padding: 12px;
        margin: 8px 0;
        font-size: 12px;
    }
    
    .product-name {
        font-weight: 600;
        color: #fff;
    }
    
    .product-price {
        color: #667eea;
        font-weight: 700;
        font-size: 14px;
    }
    
    .product-category {
        color: #a0a0a0;
        font-size: 11px;
    }
    
    /* Buttons */
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 10px 20px;
        font-weight: 600;
        width: 100%;
    }
    
    .stButton > button:hover {
        opacity: 0.9;
    }
    
    /* Text input */
    .stTextInput > div > div > input {
        background-color: #262626;
        color: white;
        border: 1px solid #404040;
        border-radius: 20px;
        padding: 12px 16px;
    }
    
    /* Sidebar */
    .sidebar {
        background-color: #000;
    }
</style>
""", unsafe_allow_html=True)


def initialize_session():
    """Initialize session state."""
    if "conversation_history" not in st.session_state:
        st.session_state.conversation_history = []
    if "current_shopper" not in st.session_state:
        st.session_state.current_shopper = None


def display_header():
    """Display the app header."""
    st.markdown("""
    <div class="header-container">
        <div class="header-title">🛍️ CurateAI</div>
        <div class="header-subtitle">AI Shopping Assistant • Powered by Claude</div>
    </div>
    """, unsafe_allow_html=True)


def format_message(role: str, content: str) -> None:
    """Display a chat message."""
    if role == "user":
        st.markdown(f'<div class="user-message">👤 {content}</div>', unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="bot-message">🤖 {content}</div>', unsafe_allow_html=True)


def display_conversation():
    """Display the conversation history."""
    st.markdown("### Chat")
    
    # Create a container for the chat
    chat_placeholder = st.container()
    
    with chat_placeholder:
        for message in st.session_state.conversation_history:
            if message["role"] == "user":
                st.markdown(f'<div class="user-message">👤 {message["content"]}</div>', unsafe_allow_html=True)
            else:
                st.markdown(f'<div class="bot-message">🤖 {message["content"]}</div>', unsafe_allow_html=True)


def get_user_input() -> str:
    """Get user input from the chat interface."""
    col1, col2 = st.columns([0.9, 0.1])
    
    with col1:
        user_input = st.text_input(
            "Type your message...",
            placeholder="e.g., Hi! I'm @priya_styles or Show me red dresses",
            key="user_input"
        )
    
    with col2:
        send_button = st.button("➤")
    
    if send_button and user_input:
        return user_input
    
    return None


def main():
    """Main app function."""
    load_dotenv()
    
    # Check for API key
    if not os.getenv("ANTHROPIC_API_KEY"):
        st.error("❌ ANTHROPIC_API_KEY not found. Please add it to your .env file.")
        st.stop()
    
    initialize_session()
    display_header()
    
    # Display info
    st.markdown("""
    **👋 Welcome to CurateAI!**
    
    Start by saying hello with your social handle (e.g., "@priya_styles") or describe what you're looking for!
    """)
    
    # Display conversation
    display_conversation()
    
    # Input area
    st.markdown("---")
    user_input = get_user_input()
    
    if user_input:
        # Display user message immediately
        format_message("user", user_input)
        
        # Get agent response
        with st.spinner("🤖 Thinking..."):
            try:
                agent_response, st.session_state.conversation_history = run_agent(
                    user_input,
                    st.session_state.conversation_history
                )
                format_message("assistant", agent_response)
            except Exception as e:
                st.error(f"Error: {str(e)}")
        
        # Rerun to update UI
        st.rerun()
    
    # Sidebar info
    with st.sidebar:
        st.markdown("### 📊 Info")
        
        # LLM Provider info
        try:
            llm_info = get_active_llm_info()
            st.markdown(f"""
            **🤖 Active LLM:**
            - Provider: {llm_info["name"]}
            - Model: {llm_info["model"]}
            - Status: {'✓ Ready' if llm_info["available"] else '✗ Not configured'}
            """)
        except Exception as e:
            st.warning(f"LLM configuration issue: {str(e)}")
        
        st.markdown("""
        **CurateAI Features:**
        - 🔍 Product search & discovery
        - 💰 Price comparison across merchants
        - 🎁 Loyalty rewards tracking
        - 🛒 Smart cart management
        - ✅ Seamless checkout
        """)
        
        st.divider()
        
        # Admin access
        if st.button("⚙️ Admin Dashboard"):
            st.switch_page("pages/admin.py")
        
        if st.button("🔄 Clear Chat"):
            st.session_state.conversation_history = []
            st.rerun()
        
        st.markdown("---")
        st.markdown("**Shopper Handles:**")
        handles = [
            "@priya_styles",
            "@rohan_fits",
            "@meera_looks",
            "@dev_casual",
            "@ananya_chic",
            "@karan_style"
        ]
        for handle in handles:
            if st.button(f"👤 {handle}"):
                st.session_state.conversation_history = []
                user_input = f"Hi! I'm {handle}"
                agent_response, st.session_state.conversation_history = run_agent(
                    user_input,
                    st.session_state.conversation_history
                )
                st.rerun()


if __name__ == "__main__":
    main()
