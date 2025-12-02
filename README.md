Team JSS Sharks – Automation & Report Generation System

A Python + Streamlit based workflow automation project developed for the Certisured Automation Showcase.
The system generates research summaries, detailed reports, quizzes, and accuracy evaluations using an LLM-powered backend.

Overview

This project automates the process of converting raw text or uploaded documents into:
    Research Summaries
    Structured Reports
    Multiple-Choice Quizzes
    Accuracy/Similarity Evaluation
    Built with Python, Streamlit, and modular helper functions.

Project Strucuture
```
    Team-JSS_Sharks/
    │
    ├── app.py                       # Main Streamlit application
    ├── accuracy_report.py           # Accuracy evaluation module
    ├── test.py                      # Testing / debugging script
    ├── requirements.txt             # Python dependencies
    ├── README.md                    # Documentation
    │
    ├── agents/                      # Multi-agent backend system
    │   ├── orchestrator.py          # Controls and coordinates all agents
    │   ├── generator_agent.py       # Generates raw MCQs
    │   ├── research_agent.py        # Reads design rules and metadata
    │   ├── solver_agent_a.py        # First solver agent (cross-checking)
    │   ├── solver_agent_b.py        # Second solver agent (verification)
    │   ├── validator_agent.py       # Validates final questions
    │   └── difficulty_agent.py      # Predicts difficulty level
    │
    ├── pages/                       # Streamlit multi-page interface
    │   ├── Quiz.py
    │   ├── Report.py
    │   └── Research_Summary.py
    │
    └── utils/                       # Helper + prompt modules
        ├── helpers.py
        ├── prompts.py
        └── validation.py
```
How to Run

    1.Install dependencies
    pip install -r requirements.txt

    2.Start the application
    streamlit run app.py

The app will automatically open in your browser.

Features

    Automated Research Summary
        Upload a text file, PDF, or enter text manually
        Generates a clean, formatted summary using prompt-based LLM logic
    Report Generator
        Converts topics into a structured academic/technical report
        Includes explanations, use-cases, advantages, drawbacks, examples
    Quiz Generator
        Automatically creates MCQs
        Includes correct answers and explanation logic
    Accuracy Evaluation Module
        Compares two pieces of text
        Produces a similarity score and breakdown
    Modular Workflow
        Clean separation of UI, logic, prompts, and helpers
        Very easy to extend for new features

Developed By

    Team JSS Sharks
    For the NITTE HydraHacks Agentic AI Hackathon.
