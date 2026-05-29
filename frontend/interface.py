"""
interface.py
------------
Streamlit frontend for the Banking AI Agent.
Communicates with the API Gateway (FastAPI) via HTTP.

Environment variables:
    API_BASE_URL: API Gateway base URL (default: http://localhost:8000)
"""

import os
import json
import requests
import streamlit as st
from datetime import datetime

# == Configuration ==
API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000").rstrip("/")

# == Page config ==
st.set_page_config(
    page_title="Banking AI Agent",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded",
)

# == Custom CSS ==
st.markdown("""
<style>
    /* Import font */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }
    
    /* Light Mode Background */
    .stApp {
        background-color: #f7f9fc;
        color: #2d3748;
    }
    
    /* Action badges for light mode */
    .badge-reply    { background: #c6f6d5; color: #22543d; padding: 4px 10px; border-radius: 12px; font-size: 11px; font-weight: 600; }
    .badge-escalate { background: #fed7d7; color: #742a2a; padding: 4px 10px; border-radius: 12px; font-size: 11px; font-weight: 600; }
    .badge-ask_more { background: #bee3f8; color: #2a4365; padding: 4px 10px; border-radius: 12px; font-size: 11px; font-weight: 600; }
    
    /* Sidebar Light Mode */
    section[data-testid="stSidebar"] {
        background-color: #ffffff;
        border-right: 1px solid #e2e8f0;
    }
    
    /* Input box Light Mode */
    .stTextInput > div > div > input {
        background-color: #ffffff;
        border: 1px solid #cbd5e0;
        color: #2d3748;
        border-radius: 8px;
    }
    .stTextInput > div > div > input:focus {
        border-color: #3182ce;
        box-shadow: 0 0 0 3px rgba(66, 153, 225, 0.2);
    }
    
    /* Metric cards Light Mode */
    [data-testid="stMetric"] {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 8px;
        padding: 12px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.03);
    }
    
    /* Escalation banner Light Mode */
    .escalate-banner {
        background: #fff5f5;
        border-left: 4px solid #e53e3e;
        padding: 16px;
        border-radius: 8px;
        margin: 12px 0;
        color: #9b2c2c;
        box-shadow: 0 2px 4px rgba(229, 62, 62, 0.05);
    }
    .escalate-banner strong {
        color: #c53030;
    }
</style>
""", unsafe_allow_html=True)


# == Helper functions ==
def call_health() -> dict:
    """Call GET /health on the API Gateway."""
    try:
        r = requests.get(f"{API_BASE_URL}/health", timeout=5)
        return r.json() if r.status_code == 200 else {"status": "error"}
    except Exception:
        return {"status": "unreachable"}


def call_config() -> dict:
    """Call GET /config on the API Gateway."""
    try:
        r = requests.get(f"{API_BASE_URL}/config", timeout=5)
        return r.json() if r.status_code == 200 else {}
    except Exception:
        return {}


def call_agent(message: str) -> dict:
    """Call POST /run-agent on the API Gateway."""
    r = requests.post(
        f"{API_BASE_URL}/run-agent",
        json={"message": message},
        timeout=180,
    )
    r.raise_for_status()
    return r.json()


def action_badge(action: str) -> str:
    """Return colored HTML badge for the action."""
    css_class = f"badge-{action}" if action in ["reply", "escalate", "ask_more"] else "badge-reply"
    label = action.upper().replace("_", " ")
    return f'<span class="{css_class}">{label}</span>'


def format_trace(trace: dict) -> str:
    """Format the workflow trace as a readable string."""
    lines = []
    for step, data in trace.items():
        lines.append(f"**{step.upper()}**")
        if isinstance(data, dict):
            for k, v in data.items():
                lines.append(f"  - {k}: {v}")
        else:
            lines.append(f"  {data}")
        lines.append("")
    return "\n".join(lines)


# == Session state ==
if "messages" not in st.session_state:
    st.session_state.messages = []   # list of {role, content, response, time}


# == Sidebar ==
with st.sidebar:
    st.markdown("## 🏦 Banking AI Agent")
    st.markdown("---")

    # System status
    st.markdown("### 📡 System Status")
    health = call_health()
    status = health.get("status", "unknown").upper()
    if status == "OK":
        st.success("🟢 API Gateway is Online")
    elif status in ["ERROR", "UNREACHABLE"]:
        st.error("🔴 API Gateway is Offline")
    else:
        st.warning("🟡 API Gateway status unknown")

    st.markdown("---")

    # Advanced settings expander
    with st.expander("🛠️ Advanced Settings", expanded=True):
        st.markdown("#### ⚙️ Configuration")
        config = call_config()
        if config:
            st.markdown("🤖 **LLM Model**")
            st.code(config.get("llm_model", "N/A"), language="text")
            st.markdown("🔗 **Intent Service**")
            st.code(f"{config.get('intent_service_host', 'N/A')}:{config.get('intent_service_port', 'N/A')}", language="text")
        else:
            st.markdown("_Configuration unavailable_")
        
        st.markdown("---")
        st.markdown("#### 🛠️ Controls")
        if st.button("🗑️ Clear Chat History", use_container_width=True):
            st.session_state.messages = []
            st.rerun()

        show_trace = st.checkbox("📊 Show Workflow Trace", value=False)

    st.markdown("---")
    st.markdown("<small>HCMUS - NLP Industry - Lab 3</small>", unsafe_allow_html=True)


# == Main area ==
st.markdown("# 🏦 Banking AI Agent")
st.markdown("Smart customer support assistant - powered by AI")
st.markdown("---")

# Chat history
chat_container = st.container()
with chat_container:
    for msg in st.session_state.messages:
        # User message using Streamlit native chat_message
        with st.chat_message("user"):
            st.markdown(msg["content"])
            st.caption(f"Time: {msg['time']}")

        resp = msg.get("response")

        # If response is not loaded yet, fetch it now with a spinner below the user message
        if resp is None:
            with st.chat_message("assistant"):
                with st.spinner("🤔 AI is processing..."):
                    try:
                        response = call_agent(msg["content"])
                        msg["response"] = response
                    except requests.exceptions.ConnectionError:
                        msg["response"] = {"error": "Cannot connect to API Gateway. Please verify Docker Compose services are running."}
                    except requests.exceptions.Timeout:
                        msg["response"] = {"error": "API Gateway request timed out."}
                    except Exception as e:
                        msg["response"] = {"error": f"Error: {e}"}
            st.rerun()

        # Bot response
        action = resp.get("final_action", "reply")
        reply  = resp.get("final_reply", "")
        trace  = resp.get("trace", {})
        error  = resp.get("error", "")

        # Fallback to draft reply if final_reply is empty/None
        if not reply and trace:
            reply = trace.get("draft", {}).get("draft_reply", "")

        # Render AI message using Streamlit native chat_message
        with st.chat_message("assistant"):
            if error:
                st.error(f"⚠️ Error: {error}")
            else:
                badge_html = action_badge(action)
                # Render response header and text
                st.markdown(f"🤖 **AI Agent** {badge_html}", unsafe_allow_html=True)
                st.markdown(reply)
                st.caption(f"Time: {msg['time']}")

                # Special case for ESCALATE: show banner
                if action == "escalate":
                    st.markdown(
                        '<div class="escalate-banner">'
                        '<strong>🎧 Human Handoff:</strong> Your request is being escalated to a human agent. '
                        'Please wait a moment while we connect you.'
                        '</div>',
                        unsafe_allow_html=True,
                    )

                # Special case for ASK_MORE: render a form to fill missing info (only for the last message)
                elif action == "ask_more" and msg == st.session_state.messages[-1]:
                    missing_info = trace.get("draft", {}).get("missing_info", [])
                    if missing_info:
                        # Wrap in a container with a border for visual separation
                        with st.container(border=True):
                            st.markdown("##### 📝 Provide missing information:")
                            with st.form(key=f"missing_info_form_{msg['time']}"):
                                form_data = {}
                                for field in missing_info:
                                    form_data[field] = st.text_input(f"Enter {field.lower().replace('_', ' ')}:", key=f"input_{field}_{msg['time']}")
                                
                                submitted_info = st.form_submit_button("Submit Information 📤")
                                if submitted_info:
                                    # Validate
                                    empty_fields = [k for k, v in form_data.items() if not v.strip()]
                                    if empty_fields:
                                        st.error(f"Please fill in all fields: {', '.join([f.replace('_', ' ') for f in empty_fields])}")
                                    else:
                                        # Construct additional message
                                        info_lines = [f"- {k.replace('_', ' ')}: {v.strip()}" for k, v in form_data.items()]
                                        additional_msg = "Additional information provided:\n" + "\n".join(info_lines)
                                        
                                        # Send response by appending user msg with response=None
                                        now_time = datetime.now().strftime("%H:%M:%S")
                                        st.session_state.messages.append({
                                            "role":     "user",
                                            "content":  additional_msg,
                                            "response": None,
                                            "time":     now_time,
                                        })
                                        st.rerun()

            if show_trace and trace:
                with st.expander("📊 Workflow Trace", expanded=False):
                    # Intent
                    intent_data = trace.get("intent", {})
                    if isinstance(intent_data, dict):
                        col1, col2 = st.columns(2)
                        col1.metric("Intent", intent_data.get("intent", "N/A"))
                        col2.metric("Confidence", f"{intent_data.get('confidence', 0):.0%}")
                        if intent_data.get("reason"):
                            st.caption(f"Reason: {intent_data['reason']}")

                    # Priority
                    priority_data = trace.get("priority", {})
                    if isinstance(priority_data, dict):
                        st.markdown(f"**Priority:** {priority_data.get('level', 'N/A')}")

                    # Full trace JSON
                    st.markdown("**Full trace:**")
                    st.json(trace)

        st.markdown("")


# == Input ==
st.markdown("---")
with st.form("chat_form", clear_on_submit=True):
    col1, col2 = st.columns([6, 1])
    with col1:
        user_input = st.text_input(
            "Enter your message:",
            placeholder="e.g., I lost my debit card, please help...",
            label_visibility="collapsed",
        )
    with col2:
        submitted = st.form_submit_button("Send 📤", use_container_width=True)

if submitted and user_input.strip():
    now = datetime.now().strftime("%H:%M:%S")
    st.session_state.messages.append({
        "role":     "user",
        "content":  user_input.strip(),
        "response": None,
        "time":     now,
    })
    st.rerun()


# == Empty state ==
if not st.session_state.messages:
    st.markdown("""
    <div style="text-align: center; padding: 60px 20px; color: #666;">
        <div style="font-size: 64px;">🏦</div>
        <h3 style="color: #888;">Start Conversation</h3>
        <p>Type a message below to start interacting with the Banking AI Agent.</p>
        <br>
        <p style="color: #555;"><strong>Example Queries:</strong></p>
        <p style="color: #555;">• "I lost my debit card"</p>
        <p style="color: #555;">• "My bank transfer failed, what should I do?"</p>
        <p style="color: #555;">• "What is today's exchange rate for USD?"</p>
    </div>
    """, unsafe_allow_html=True)
