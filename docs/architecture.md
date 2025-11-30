# System Architecture

## Overview
The Smart Research & Learning Assistant is built on a multi-agent architecture where specialized agents collaborate to achieve complex research goals. The system uses a central **Orchestrator Agent** to manage the workflow and route tasks to domain-specific agents.

## Agent Workflow

### 1. Sequential Research Flow
```
User Query -> Orchestrator -> Research Agent -> Synthesis Agent -> Knowledge Manager -> User
```
1. **Orchestrator** receives the query and identifies the "research" intent.
2. **Research Agent** uses Google Search and custom tools (Web Scraper, PDF Parser) to gather raw information.
3. **Synthesis Agent** processes the raw text, extracting key themes, summaries, and citations.
4. **Knowledge Manager** stores the synthesized insights into the **Memory Bank** for long-term retention.
5. The final summary is presented to the user.

### 2. Quiz & Retention Flow
```
User Query -> Orchestrator -> Quiz Generator -> Knowledge Manager -> User
```
1. **Orchestrator** identifies the "quiz" intent.
2. **Quiz Generator** requests relevant knowledge from the **Knowledge Manager**.
3. **Knowledge Manager** retrieves context from the **Memory Bank**.
4. **Quiz Generator** creates a personalized quiz based on the retrieved context.
5. The quiz is presented to the user.

## Data Flow

### Memory Bank
The Memory Bank serves as the central repository for all learned information. It stores:
- **Summaries**: High-level overviews of research topics.
- **Key Points**: Atomic facts extracted from sources.
- **Sources**: Metadata about where information came from (URL, Title, Author).

### Context Management
The **Session Service** maintains the short-term context of the current interaction, allowing for follow-up questions and iterative research.

## Tools & Services

- **Google Search**: Primary information retrieval.
- **Web Scraper**: Extracts clean text from web pages.
- **PDF Parser**: Extracts text from academic papers.
- **Citation Formatter**: Ensures standardized citation styles.
- **Knowledge Graph**: Maps relationships between concepts (using NetworkX).
