import streamlit as st
import asyncio
import logging
import sys
import os

# Add project root to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from google import genai
from src.utils.config import Config
from src.utils.logging_config import setup_logging
from src.agents.orchestrator import OrchestratorAgent
from src.memory.memory_bank import MemoryBankService
from src.memory.session_service import SessionService
from src.tools.pdf_parser import PDFParserTool
from src.tools.google_drive import GoogleDriveTool

# Page config
st.set_page_config(
    page_title="Smart Research Assistant",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        color: #1E88E5;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.5rem;
        font-weight: 600;
        color: #424242;
        margin-top: 2rem;
    }
    .card {
        background-color: #f9f9f9;
        color: #333333;
        padding: 1.5rem;
        border-radius: 10px;
        border-left: 5px solid #1E88E5;
        margin-bottom: 1rem;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .source-tag {
        background-color: #e3f2fd;
        color: #1565c0;
        padding: 0.2rem 0.5rem;
        border-radius: 4px;
        font-size: 0.8rem;
        margin-right: 0.5rem;
    }
</style>
""", unsafe_allow_html=True)

# Initialize services (cached)
@st.cache_resource
def get_orchestrator():
    setup_logging()
    try:
        Config.validate()
        client = genai.Client(api_key=Config.GOOGLE_API_KEY)
        memory_service = MemoryBankService(client)
        session_service = SessionService()
        return OrchestratorAgent(client, memory_service, session_service)
    except Exception as e:
        st.error(f"Failed to initialize: {e}")
        return None

orchestrator = get_orchestrator()

# Sidebar
with st.sidebar:
    st.image("https://img.icons8.com/fluency/96/student-male.png", width=80)
    st.title("Research AI")
    st.markdown("---")
    
    mode = st.radio("Mode", ["Research", "Quiz"])
    
    st.markdown("### Settings")
    
    research_mode = "Standard" # Default
    if mode == "Research":
        research_mode = st.radio(
            "Research Mode", 
            ["Standard", "Deep Dive (Parallel)", "Refined (Loop)"],
            help="Standard: Normal research.\nDeep Dive: Splits topic into sub-topics.\nRefined: Self-corrects to improve quality."
        )
    
    st.markdown("---")
    
    # Knowledge Base Stats
    st.markdown("### 🧠 Knowledge Base")
    if orchestrator:
        try:
            # Access graph tool directly for stats (hacky but works for demo)
            graph = orchestrator.knowledge_manager.graph_tool.graph
            st.metric("Concepts", len(graph.nodes))
            st.metric("Connections", len(graph.edges))
        except Exception as e:
            st.caption("Graph not loaded")
            
    st.markdown("---")
    st.info("Powered by Google Gemini 2.5 Flash Lite")

# Main Content
st.markdown('<div class="main-header">🎓 Smart Research & Learning Assistant</div>', unsafe_allow_html=True)

if "messages" not in st.session_state:
    st.session_state.messages = []

# Initialize pending context
if "pending_context" not in st.session_state:
    st.session_state.pending_context = ""

# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if "data" in message:
            data = message["data"]
            if data.get("type") == "research_result":
                st.markdown(f"### 📑 Summary")
                st.write(data.get("summary"))
                
                st.markdown(f"### 🔑 Key Points")
                for point in data.get("key_points", []):
                    if isinstance(point, dict):
                        st.markdown(f"**• {point.get('point')}**")
                        if point.get('evidence'):
                            st.caption(f"_{point.get('evidence')}_")
                    else:
                        st.markdown(f"- {point}")
                
                st.markdown(f"*Based on {data.get('sources', 0)} sources*")

# Attachments Section
with st.expander("📎 Attach Files (Context)", expanded=False):
    tab1, tab2 = st.tabs(["💻 From Computer", "☁️ From Google Drive"])
    
    with tab1:
        uploaded_file = st.file_uploader("Upload a PDF", type=["pdf"], key="main_uploader")
        if uploaded_file:
            with st.spinner("Processing PDF..."):
                parser = PDFParserTool()
                text = parser.parse_pdf(file_obj=uploaded_file)
                st.session_state.pending_context = text
                st.success(f"Attached: {uploaded_file.name}")
                st.caption(f"Extracted {len(text)} characters")

    with tab2:
        drive_query = st.text_input("Search Drive File", placeholder="e.g., Project_Specs.pdf")
        if st.button("Search & Attach"):
            drive_tool = GoogleDriveTool()
            # Simulate finding a file
            st.info(f"Searching Drive for '{drive_query}'...")
            # In a real app, we'd get the file content here. 
            # For now, we'll simulate a successful attach.
            simulated_content = f"This is the simulated content of the file '{drive_query}' from Google Drive."
            st.session_state.pending_context = simulated_content
            st.success(f"Attached: {drive_query}")
            st.caption("Simulated content attached.")

# Chat input
if prompt := st.chat_input("What would you like to research today?"):
    # Handle Modes
    final_prompt = prompt
    
    # Inject Context
    if st.session_state.pending_context:
        final_prompt = f"Context from attached file:\n{st.session_state.pending_context}\n\nQuestion: {prompt}"
        # Clear context after using it so it doesn't persist to next query
        st.session_state.pending_context = ""
        st.toast("Context used for this query.")
    
    if mode == "Quiz":
        final_prompt = f"quiz: {prompt}"
    elif mode == "Research":
        if research_mode == "Deep Dive (Parallel)":
            final_prompt = f"parallel_research: {prompt}"
        elif research_mode == "Refined (Loop)":
            final_prompt = f"loop_refinement: {prompt}"

    # Add user message (display original prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Generate response
    with st.chat_message("assistant"):
        if not orchestrator:
            st.error("System not initialized. Please check API keys.")
        else:
            message_placeholder = st.empty()
            message_placeholder.markdown("🔍 *Researching... This may take a moment...*")
            
            try:
                # Run async orchestrator in sync streamlit
                result = asyncio.run(orchestrator.process_query(final_prompt))
                
                if result.get("type") == "research_result":
                    response_text = "Here is what I found:"
                    
                    # Update placeholder
                    message_placeholder.markdown(response_text)
                    
                    # Display structured results
                    st.markdown(f'<div class="card"><h3>📑 Executive Summary</h3>{result.get("summary")}</div>', unsafe_allow_html=True)
                    
                    st.markdown("### 🔑 Key Findings")
                    key_points = result.get("key_points", [])
                    if key_points:
                        for point in key_points:
                            if isinstance(point, dict):
                                st.markdown(f"**• {point.get('point')}**")
                                if point.get('evidence'):
                                    st.caption(f"_{point.get('evidence')}_")
                            else:
                                st.info(point)
                    else:
                        st.info("No key points found.")
                        
                    st.caption(f"Synthesized from {result.get('sources', 0)} sources")
                    
                    # Save to history with data
                    st.session_state.messages.append({
                        "role": "assistant", 
                        "content": response_text,
                        "data": result
                    })
                    
                elif result.get("type") == "quiz":
                    st.success("Quiz Generated!")
                    quiz_data = result.get("data", {})
                    for i, q in enumerate(quiz_data.get("questions", [])):
                        st.markdown(f"**Q{i+1}: {q.get('question')}**")
                        st.radio(f"Select answer for Q{i+1}", q.get('options', []), key=f"q_{i}")
                        with st.expander("Show Answer"):
                            st.write(f"Correct Answer: {q.get('answer')}")
                            
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": "I've generated a quiz for you above."
                    })
                
                else:
                    response_text = str(result)
                    message_placeholder.markdown(response_text)
                    st.session_state.messages.append({"role": "assistant", "content": response_text})
                    
            except Exception as e:
                st.error(f"An error occurred: {e}")
