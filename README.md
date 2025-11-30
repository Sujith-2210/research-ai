# Smart Research & Learning Assistant 🎓

## The Pitch

### Core Concept & Value
The **Smart Research & Learning Assistant** is an advanced multi-agent system designed to transform how users consume and retain information. In an era of information overload, simply finding data isn't enough. This agent doesn't just "search"—it **researches, synthesizes, and teaches**.

**Key Value Proposition:**
*   **Deep Research**: Goes beyond simple summaries by using a "Split Execution Strategy" to aggregate data from multiple sources.
*   **Active Learning**: Automatically generates quizzes based on the researched content to reinforce memory (using Spaced Repetition principles).
*   **Knowledge Graph**: Builds a persistent graph of concepts, allowing the agent to connect new information with what you've already learned.

### The Problem
Students and researchers face two main challenges:
1.  **Fragmentation**: Information is scattered across hundreds of tabs and PDFs.
2.  **Retention**: We forget 70% of what we read within 24 hours (Ebbinghaus Forgetting Curve).

### The Solution
Our solution is an **Orchestrator-Worker Agent System** that:
1.  **Aggregates**: Scrapes web and PDF content into a unified context.
2.  **Synthesizes**: Uses LLMs to create structured summaries.
3.  **Reinforces**: Creates interactive quizzes to combat forgetting.

---

## The Implementation

### Architecture
The system follows a **Hub-and-Spoke** architecture managed by an `OrchestratorAgent`.

```mermaid
graph TD
    User[User / Streamlit UI] --> Orchestrator[Orchestrator Agent]
    Orchestrator --> Router{Intent Router}
    
    Router -->|Research| ResearchAgent[Research Agent]
    Router -->|Quiz| QuizAgent[Quiz Generator]
    Router -->|Refine| LoopFlow[Loop Refinement]
    
    ResearchAgent --> Tools[Tools: Search, Scraper, PDF]
    ResearchAgent --> Synthesis[Synthesis Agent]
    
    Synthesis --> Memory[Memory Bank & Knowledge Graph]
    QuizAgent --> Memory
```

### Key Features (Technical Implementation)
1.  **Multi-Agent Orchestration**: The `OrchestratorAgent` dynamically routes tasks (Research vs. Quiz) and manages handoffs between specialized agents.
2.  **Tool Use & Fallbacks**: Implements a custom **Split Execution Strategy** to support models like `gemini-2.5-flash-lite` that lack native function calling, ensuring robustness across model tiers.
3.  **RAG & Knowledge Graph**: Uses a NetworkX-based graph to store concepts and relationships, enabling the agent to "remember" past topics and provide context-aware answers.

### Tech Stack
*   **Core**: Python 3.9+
*   **AI**: Google Gemini (Pro & Flash Lite) via `google-genai` SDK.
*   **Frontend**: Streamlit.
*   **Data**: NetworkX (Graph), ChromaDB (Vector Store - *planned*).

---

## Setup Instructions

### Prerequisites
*   Python 3.9+
*   Google Cloud API Key (Gemini)

### Installation
1.  Clone the repository:
    ```bash
    git clone https://github.com/yourusername/research-ai.git
    cd research-ai
    ```
2.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```
3.  Set up environment variables:
    ```bash
    cp .env.example .env
    # Edit .env and add your GOOGLE_API_KEY
    ```

### Running the Agent
Start the Streamlit interface:
```bash
streamlit run src/app.py
```

### Running the Notebook
Open `notebooks/submission_demo.py` (or convert to .ipynb) to run the programmatic demo.

---

## Bonus: Video Demo
[Link to YouTube Video]

*   **Problem**: Information Overload.
*   **Agents**: Orchestrator, Research, Quiz.
*   **Demo**: Showing Deep Dive research and Quiz generation.
