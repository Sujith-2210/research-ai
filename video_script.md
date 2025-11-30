# Video Submission Script (Target: < 3 mins)

## 0:00 - 0:30: The Problem
*   **Visual**: Show a screen cluttered with 20 open tabs and a confused user face.
*   **Audio**: "We live in an age of information overload. Researching a new topic means drowning in tabs, and worse, we forget 70% of what we read by the next day. We need a tool that doesn't just search, but actually helps us *learn*."

## 0:30 - 1:00: The Solution (Agents)
*   **Visual**: Show the Architecture Diagram (from README).
*   **Audio**: "Meet the Smart Research Assistant. It's not just a chatbot; it's a multi-agent system.
    *   The **Orchestrator** understands your intent.
    *   The **Research Agent** browses the web and reads PDFs for you.
    *   The **Quiz Agent** challenges you to ensure you remember it."

## 1:00 - 2:00: Demo
*   **Visual**: Screen recording of Streamlit App.
    1.  **Action**: Select "Deep Dive" mode. Type "Future of Quantum Computing".
    2.  **Visual**: Show the "Researching..." spinner and the final structured report.
    3.  **Action**: Click "Attach Files", upload a PDF.
    4.  **Audio**: "It can even read your local documents to provide context-aware answers."
    5.  **Action**: Switch mode to "Quiz".
    6.  **Visual**: Show the generated quiz and answering a question.
    7.  **Audio**: "And finally, it turns that research into a quiz to test your knowledge."

## 2:00 - 2:30: The Build & Tech
*   **Visual**: Quick scroll through VS Code (showing `orchestrator.py` and `graph_tool.py`).
*   **Audio**: "Built with Google Gemini 2.5 Flash Lite, we implemented a custom Split Execution Strategy to handle complex tool use efficiently. We use a Knowledge Graph to persist concepts, making the agent smarter over time."

## 2:30 - 3:00: Conclusion
*   **Visual**: "Smart Research Assistant" Logo/Title.
*   **Audio**: "Stop searching. Start learning. Thank you."
