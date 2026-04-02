"""
CurateAI Admin Dashboard
Manage LLM configurations, API keys, and provider settings
"""

import streamlit as st
import os
from config import (
    load_config,
    save_config,
    get_all_config,
    list_all_providers,
    get_provider_info,
    set_api_key,
    enable_provider,
    disable_provider,
    set_active_provider,
    set_active_model,
    reset_config,
)
from llm_adapter import LLMAdapter

# Page config
st.set_page_config(
    page_title="CurateAI Admin",
    page_icon="⚙️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .admin-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 20px;
        border-radius: 12px;
        margin-bottom: 20px;
        color: white;
    }
    .status-badge {
        display: inline-block;
        padding: 5px 10px;
        border-radius: 5px;
        font-weight: bold;
        font-size: 12px;
    }
    .status-enabled {
        background-color: #10b981;
        color: white;
    }
    .status-disabled {
        background-color: #ef4444;
        color: white;
    }
    .status-ok {
        background-color: #3b82f6;
        color: white;
    }
</style>
""", unsafe_allow_html=True)


def display_header():
    """Display admin dashboard header."""
    st.markdown("""
    <div class="admin-header">
        <h1>⚙️ CurateAI Admin Dashboard</h1>
        <p>Manage LLM providers, API keys, and application settings</p>
    </div>
    """, unsafe_allow_html=True)


def display_provider_status():
    """Display status of all providers."""
    st.subheader("📊 Provider Status")
    
    col1, col2, col3 = st.columns(3)
    
    providers = list_all_providers()
    enabled_count = sum(1 for p in providers if get_provider_info(p)["enabled"])
    
    with col1:
        st.metric("Total Providers", len(providers))
    
    with col2:
        st.metric("Enabled", enabled_count)
    
    with col3:
        st.metric("Configured", sum(1 for p in providers if get_provider_info(p)["has_api_key"]))
    
    st.divider()


def manage_api_keys():
    """Manage API keys for each provider."""
    st.subheader("🔑 API Key Configuration")
    
    providers = list_all_providers()
    
    for provider in providers:
        info = get_provider_info(provider)
        
        with st.expander(f"{info['name']}", expanded=False):
            col1, col2 = st.columns([3, 1])
            
            with col1:
                api_key = st.text_input(
                    f"API Key for {provider}",
                    value="••••••••" if info["has_api_key"] else "",
                    type="password",
                    key=f"key_{provider}",
                    placeholder="Enter your API key"
                )
                
                if api_key and api_key != "••••••••":
                    if st.button(f"Save Key for {provider}", key=f"save_{provider}"):
                        set_api_key(provider, api_key)
                        st.success(f"✓ API key saved for {provider}")
                        st.rerun()
            
            with col2:
                st.write("")  # Spacing
                st.write("")
                # Enable/Disable toggle
                is_enabled = info["enabled"]
                
                if is_enabled:
                    if st.button(f"Disable {provider}", key=f"disable_{provider}"):
                        disable_provider(provider)
                        st.warning(f"Provider {provider} disabled")
                        st.rerun()
                else:
                    if st.button(f"Enable {provider}", key=f"enable_{provider}"):
                        enable_provider(provider)
                        st.success(f"Provider {provider} enabled")
                        st.rerun()
            
            # Display status
            col1, col2, col3 = st.columns(3)
            
            with col1:
                status = "ENABLED" if info["enabled"] else "DISABLED"
                status_class = "status-enabled" if info["enabled"] else "status-disabled"
                st.markdown(f`<span class="status-badge {status_class}">{status}</span>`, unsafe_allow_html=True)
            
            with col2:
                has_key = "✓ Configured" if info["has_api_key"] else "✗ Not Configured"
                key_class = "status-ok" if info["has_api_key"] else "status-disabled"
                st.markdown(f`<span class="status-badge {key_class}">{has_key}</span>`, unsafe_allow_html=True)
            
            # Model selection
            if info["models"]:
                current_model = info["active_model"]
                selected_model = st.selectbox(
                    f"Select Model for {provider}",
                    options=info["models"],
                    index=info["models"].index(current_model) if current_model in info["models"] else 0,
                    key=f"model_{provider}"
                )
                
                if selected_model != current_model:
                    set_active_model(provider, selected_model)
                    st.success(f"Model updated to {selected_model}")
                    st.rerun()
    
    st.divider()


def test_connections():
    """Test LLM provider connections."""
    st.subheader("🧪 Test Provider Connections")
    
    providers = list_all_providers()
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        selected_provider = st.selectbox(
            "Select provider to test",
            options=providers,
            format_func=lambda p: get_provider_info(p)["name"]
        )
    
    with col2:
        st.write("")
        st.write("")
        if st.button("🔗 Test Connection", key="test_conn"):
            with st.spinner(f"Testing {get_provider_info(selected_provider)['name']}..."):
                success, message = LLMAdapter.test_provider_connection(selected_provider)
                
                if success:
                    st.success(message)
                else:
                    st.error(message)
    
    st.divider()


def active_provider_settings():
    """Configure active provider settings."""
    st.subheader("⚡ Active Provider")
    
    config = get_all_config()
    providers = list_all_providers()
    current_active = config.get("active_provider", "claude")
    
    # Provider selector
    selected_provider = st.selectbox(
        "Select Active Provider",
        options=providers,
        index=providers.index(current_active) if current_active in providers else 0,
        format_func=lambda p: get_provider_info(p)["name"],
        key="active_provider_select"
    )
    
    if selected_provider != current_active:
        set_active_provider(selected_provider)
        st.success(f"✓ Active provider changed to {get_provider_info(selected_provider)['name']}")
        st.rerun()
    
    # Display current active provider info
    info = get_provider_info(selected_provider)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Current Provider", info["name"])
    
    with col2:
        st.metric("Active Model", info["active_model"])
    
    with col3:
        status = "✓ Ready" if info["has_api_key"] and info["enabled"] else "✗ Not Ready"
        st.metric("Status", status)
    
    st.divider()


def provider_templates():
    """Show API key format templates and guides."""
    st.subheader("📚 API Key Guides")
    
    guides = {
        "claude": {
            "name": "Claude (Anthropic)",
            "format": "sk-ant-XXXXXXXXXXXXXXXXXXXXXXXXXX",
            "url": "https://console.anthropic.com/account/keys",
            "docs": "https://docs.anthropic.com/claude/reference/getting-started-with-the-api"
        },
        "gpt-4": {
            "name": "GPT-4 (OpenAI)",
            "format": "sk-XXXXXXXXXXXXXXXXXXXXXXXXXX",
            "url": "https://platform.openai.com/account/api-keys",
            "docs": "https://platform.openai.com/docs/guides/gpt-4"
        },
        "gpt-3.5": {
            "name": "GPT-3.5 (OpenAI)",
            "format": "sk-XXXXXXXXXXXXXXXXXXXXXXXXXX",
            "url": "https://platform.openai.com/account/api-keys",
            "docs": "https://platform.openai.com/docs/guides/gpt-3-5"
        },
        "gemini": {
            "name": "Gemini (Google)",
            "format": "AIzaSyXXXXXXXXXXXXXXXXXXXXXXXXXXX",
            "url": "https://aistudio.google.com/app/apikey",
            "docs": "https://ai.google.dev/docs"
        },
        "llama": {
            "name": "Llama (Together)",
            "format": "XXXXXXXXXXXXXXXXXXXXXXXXXX",
            "url": "https://api.together.xyz/",
            "docs": "https://docs.together.ai/reference/inference"
        },
    }
    
    selected_guide = st.selectbox(
        "Select a provider",
        options=list(guides.keys()),
        format_func=lambda k: guides[k]["name"],
        key="guide_select"
    )
    
    guide = guides[selected_guide]
    
    st.write(f"### {guide['name']}")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**API Key Format:**")
        st.code(guide["format"], language="text")
        
        if st.button(f"Get API Key", key=f"get_link_{selected_guide}"):
            st.markdown(f"[Open {guide['name']} Console]({guide['url']})")
    
    with col2:
        st.write("**Documentation:**")
        st.markdown(f"[{guide['name']} API Docs]({guide['docs']})")
    
    st.divider()


def system_settings():
    """System-wide settings."""
    st.subheader("⚙️ System Settings")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("📊 Export Configuration"):
            config = get_all_config()
            st.json(config)
            st.download_button(
                label="Download Config",
                data=str(config),
                file_name="curate_ai_config.json",
                mime="application/json"
            )
    
    with col2:
        if st.button("🔄 Reset to Defaults"):
            if st.checkbox("Confirm reset to defaults"):
                reset_config()
                st.success("✓ Configuration reset to defaults")
                st.rerun()
    
    st.divider()


def main():
    """Main admin dashboard."""
    display_header()
    
    # Tabs for different sections
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "Status",
        "API Keys",
        "Active Provider",
        "Tests",
        "Guides"
    ])
    
    with tab1:
        display_provider_status()
        
        # Quick status overview
        st.subheader("📋 Provider Details")
        providers = list_all_providers()
        
        status_data = []
        for provider in providers:
            info = get_provider_info(provider)
            status_data.append({
                "Provider": info["name"],
                "Enabled": "✓" if info["enabled"] else "✗",
                "API Key": "✓" if info["has_api_key"] else "✗",
                "Model": info["active_model"],
            })
        
        st.table(status_data)
    
    with tab2:
        manage_api_keys()
    
    with tab3:
        active_provider_settings()
    
    with tab4:
        test_connections()
    
    with tab5:
        provider_templates()
        system_settings()
    
    # Sidebar
    with st.sidebar:
        st.markdown("### ℹ️ About")
        st.info("""
        **CurateAI Admin Panel**
        
        Manage multiple LLM providers and configurations in one place.
        
        Supported providers:
        - Claude (Anthropic)
        - GPT-4 / GPT-3.5 (OpenAI)
        - Gemini (Google)
        - Llama (Together)
        """)
        
        st.divider()
        
        if st.button("← Back to Chat"):
            st.switch_page("pages/app.py" if st.secrets.get("ENVIRONMENT") != "production" else "app.py")


if __name__ == "__main__":
    main()
