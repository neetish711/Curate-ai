"""
Integration Example - Connecting Multi-Agent System to Streamlit

This shows how to integrate the new multi-agent architecture with
the existing Streamlit app with minimal changes.
"""

import streamlit as st
import asyncio
import json
from pathlib import Path

# Multi-agent imports
from agents import get_orchestrator, reset_orchestrator
from core import get_memory_manager, reset_memory, get_llm_manager, get_prompt_manager

# ============================================================================
# SETUP
# ============================================================================

st.set_page_config(
    page_title="CurateAI - Multi-Agent",
    page_icon="🛍️",
    layout="wide"
)

# Initialize session state
if "orchestrator" not in st.session_state:
    st.session_state.orchestrator = get_orchestrator()
    st.session_state.memory = get_memory_manager()

if "debug_mode" not in st.session_state:
    st.session_state.debug_mode = False

if "conversation_history" not in st.session_state:
    st.session_state.conversation_history = []


# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

async def process_message(user_input: str, image_path: str = None):
    """Process user message through multi-agent system"""
    orchestrator = st.session_state.orchestrator
    
    # Show thinking indicator
    with st.spinner("🤔 Processing..."):
        result = await orchestrator.process_user_input(
            user_input,
            image_path=image_path,
            debug_mode=st.session_state.debug_mode
        )
    
    return result


def display_response(result: dict):
    """Display agent response in chat format"""
    with st.chat_message(
        "assistant",
        avatar="🤖" if result.get("status") == "error" else "✨"
    ):
        st.write(result.get("response", "No response"))
        
        # Show agent attribution (unless router)
        if result.get("agent_id") != "router":
            cols = st.columns([1, 1, 1])
            with cols[0]:
                st.caption(f"👤 {result.get('agent_name', 'Unknown')}")
            with cols[1]:
                confidence = result.get("confidence", 0.0)
                confidence_bar = "█" * int(confidence * 10)
                st.caption(f"📊 {confidence_bar} {confidence:.0%}")
            with cols[2]:
                status_emoji = "✅" if result.get("status") == "success" else "⚠️"
                st.caption(f"{status_emoji} {result.get('status', 'unknown')}")

        # Show debug info if available
        if "debug" in result:
            with st.expander("🔍 Debug Information"):
                st.json(result["debug"])


def sidebar_agent_config():
    """Sidebar for agent configuration"""
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        llm_manager = get_llm_manager()
        
        # API Key Status
        st.subheader("API Key Status")
        validation = llm_manager.validate_setup()
        
        for provider, configured in validation.items():
            status = "✅ Configured" if configured else "❌ Missing"
            st.write(f"{provider.title()}: {status}")
        
        # Agent Configuration
        st.subheader("Agent Models")
        
        agents = ["identity", "discovery", "pricing", "loyalty", "checkout"]
        for agent_id in agents:
            with st.expander(f"📋 {agent_id.title()} Agent"):
                config = llm_manager.get_agent_config(agent_id)
                
                col1, col2 = st.columns(2)
                with col1:
                    providers = llm_manager.list_providers()
                    selected_provider = st.selectbox(
                        "Provider",
                        providers,
                        index=providers.index(config.provider),
                        key=f"provider_{agent_id}"
                    )
                
                with col2:
                    models = llm_manager.list_models(selected_provider)
                    selected_model = st.selectbox(
                        "Model",
                        models,
                        index=models.index(config.model) if config.model in models else 0,
                        key=f"model_{agent_id}"
                    )
                
                if st.button("Save", key=f"save_{agent_id}"):
                    if st.session_state.orchestrator.set_agent_model(
                        agent_id,
                        selected_provider,
                        selected_model
                    ):
                        st.success("✅ Agent configuration updated!")
                    else:
                        st.error("❌ Failed to update agent configuration")
        
        # Debug Mode
        st.subheader("Advanced")
        st.session_state.debug_mode = st.checkbox(
            "Debug Mode",
            value=st.session_state.debug_mode,
            help="Show routing decisions and agent details"
        )
        
        # Session Management
        if st.button("🔄 Reset Session"):
            reset_orchestrator()
            reset_memory()
            st.session_state.orchestrator = get_orchestrator()
            st.session_state.memory = get_memory_manager()
            st.session_state.conversation_history = []
            st.success("Session reset!")


def sidebar_shopper_selection():
    """Quick shopper selection"""
    with st.sidebar:
        st.subheader("👥 Select Shopper")
        
        shoppers = {
            "@priya_styles": "Priya - Gold Tier",
            "@rohan_fits": "Rohan - Silver Tier",
            "@meera_looks": "Meera - Platinum Tier",
            "@dev_casual": "Dev - Silver Tier",
            "@ananya_chic": "Ananya - Gold Tier",
            "@karan_style": "Karan - Silver Tier"
        }
        
        selected_shopper = st.selectbox(
            "Quick login:",
            list(shoppers.keys()),
            format_func=lambda x: shoppers[x]
        )
        
        if st.button(f"Login as {selected_shopper}", key="quick_login"):
            asyncio.run(process_message(f"I'm {selected_shopper}"))
            st.rerun()


def sidebar_stats():
    """Show session statistics"""
    with st.sidebar:
        st.subheader("📊 Session Stats")
        
        orchestrator = st.session_state.orchestrator
        summary = orchestrator.get_session_summary()
        
        st.metric("Messages", summary.get("total_messages", 0))
        st.metric("Routing Decisions", summary.get("total_routing_decisions", 0))
        
        agent_usage = summary.get("agent_usage", {})
        if agent_usage:
            st.caption("Agent Usage:")
            for agent, count in agent_usage.items():
                st.write(f"• {agent}: {count}")
        
        cart_info = summary.get("shopping_context", {})
        if cart_info.get("cart_items_count", 0) > 0:
            st.metric("Cart Items", cart_info["cart_items_count"])
            st.metric("Cart Total", f"₹{cart_info.get('cart_value', 0):.2f}")


# ============================================================================
# MAIN APP
# ============================================================================

def main():
    # Header
    col1, col2 = st.columns([3, 1])
    with col1:
        st.title("🛍️ CurateAI - Multi-Agent Shopping")
    with col2:
        if st.button("⚙️ Admin Panel", key="admin_btn"):
            st.switch_page("pages/admin.py")

    st.caption("Powered by multi-LLM agents with intelligent routing")

    # Sidebars
    sidebar_agent_config()
    sidebar_shopper_selection()
    sidebar_stats()

    # Main chat area
    st.divider()
    
    # Display conversation history
    for i, msg in enumerate(st.session_state.conversation_history):
        if msg["role"] == "user":
            with st.chat_message("user", avatar="👤"):
                st.write(msg["content"])
        else:
            # Agent message - display with formatting
            display_response(msg)

    # User input
    st.divider()
    col1, col2 = st.columns([4, 1])
    
    with col1:
        user_input = st.chat_input(
            "Type your message here...",
            placeholder="e.g., 'Show me red ethnic dresses'"
        )
    
    with col2:
        uploaded_file = st.file_uploader("📸 Image", type=["jpg", "png", "jpeg"])

    # Process input
    if user_input:
        # Add user message to display
        with st.chat_message("user", avatar="👤"):
            st.write(user_input)

        # Process through orchestrator
        result = asyncio.run(process_message(user_input, None))

        # Display response
        display_response(result)

        # Store in history
        st.session_state.conversation_history.append({
            "role": "user",
            "content": user_input
        })
        st.session_state.conversation_history.append({
            "role": "assistant",
            "content": result
        })

        # Rerun to update display
        st.rerun()

    elif uploaded_file:
        st.info("📸 Image uploaded. Please describe what you'd like to find.")


# ============================================================================
# COMPARISON TABLE - OLD vs NEW
# ============================================================================

if st.session_state.debug_mode:
    with st.expander("📚 Architecture Information"):
        st.subheader("What Changed?")
        
        comparison = {
            "Aspect": [
                "Agent Type",
                "Routing",
                "Prompts",
                "LLM Config",
                "Tool Access",
                "Debugging"
            ],
            "Old System": [
                "Single generic agent",
                "Manual (developer)",
                "Monolithic (1 prompt)",
                "Global (all agents same)",
                "All tools to all agents",
                "Limited tracing"
            ],
            "New System": [
                "6 specialized agents",
                "Automatic via Router Agent",
                "Sectioned (8 parts)",
                "Per-agent config",
                "Targeted tools per agent",
                "Full routing traces"
            ]
        }
        
        st.table(comparison)
        
        st.subheader("Agents in Action")
        orchestrator = st.session_state.orchestrator
        status = orchestrator.get_orchestrator_status()
        
        for agent_id, agent_info in status["agents"].items():
            col1, col2, col3 = st.columns(3)
            with col1:
                st.write(f"**{agent_info['name']}**")
            with col2:
                st.caption(f"{agent_info['provider']}/{agent_info['model']}")
            with col3:
                status_icon = "✅" if agent_info.get("enabled") else "❌"
                st.caption(status_icon)


if __name__ == "__main__":
    main()
