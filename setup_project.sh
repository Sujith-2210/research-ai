#!/bin/bash

# Create directories
mkdir -p src/agents
mkdir -p src/tools
mkdir -p src/memory
mkdir -p src/utils
mkdir -p src/evaluation
mkdir -p mcp_servers
mkdir -p tests
mkdir -p docs
mkdir -p data/knowledge_base
mkdir -p data/test_data
mkdir -p notebooks

# Create __init__.py files
touch src/__init__.py
touch src/agents/__init__.py
touch src/tools/__init__.py
touch src/memory/__init__.py
touch src/utils/__init__.py
touch src/evaluation/__init__.py
touch tests/__init__.py

# Create initial files
touch src/main.py
touch requirements.txt
touch .env.example
touch README.md

echo "Project structure created successfully."
