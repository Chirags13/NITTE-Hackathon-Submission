#!/bin/bash
# Run research agent (writes design_rules.json)
python agents/research_agent.py
# Generate validated questions (12)
python agents/orchestrator.py --target 12 --domains "TSD,Work,Profit,Mixture,Age,Pipes"
# Publish to Google Forms (requires setup)
python publisher/google_forms_publisher.py data/validated_questions.json --title "HydraHacks Quiz"
