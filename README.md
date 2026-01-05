# PEV HTML Agent

## Overview
This project demonstrates a **Planner-Executor-Verifier (PEV)** architecture for generating HTML/CSS websites. It leverages **Lyzr** **Langchain** and **Groq** (using Llama 3 models) to autonomously plan a website structure, generate the code for each section, and verify the quality of the output.

## Architecture: PEV
1.  **Planner**: breaking down the user's request into a structured JSON plan (Sections, Design constraints) uses Lyzr AI.
2.  **Executor (Generator)**: Creating the actual HTML and CSS code for each section based on the plan uses Grok.
3.  **Verifier (Evaluator)**: Reviewing the generated code for semantic correctness, accessibility, and design compliance Grok.

## Technologies
-   **Lyzr** (Agent Framework/API) for Planner agent
-   **Groq** (High-speed inference for Llama 3) for Executor and Verifier Agent
-   **LangChain** (Orchestration)
-   **Streamlit** (User Interface)

> [!NOTE]
> **Disclaimer**: This is not a perfect implementation because we were hitting rate limits with the APIs. However, this codebase serves as a good example to understand the PEV architecture and how autonomous coding agents can be structured.
