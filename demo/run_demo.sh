#!/bin/bash

echo "🚀 Starting Multi-Agent Demo..."

echo "----------------------------------------"
echo " Running Research Agent"
echo "----------------------------------------"
python agents/research_agent.py
echo ""

echo "----------------------------------------"
echo "Generating Raw Questions (Generator Agent)"
echo "----------------------------------------"
python agents/generator_agent.py
echo ""

echo "----------------------------------------"
echo " Solving Questions (Solver Agents A & B)"
echo "----------------------------------------"
python agents/solver_agent_a.py
python agents/solver_agent_b.py
echo ""

echo "----------------------------------------"
echo " Difficulty Classification (Difficulty Agent)"
echo "----------------------------------------"
python agents/difficulty_agent.py
echo ""

echo "----------------------------------------"
echo " Validating Questions (Validator Agent)"
echo "----------------------------------------"
python agents/validator_agent.py
echo ""

echo "----------------------------------------"
echo " Orchestrating Final Output (Orchestrator)"
echo "----------------------------------------"
python agents/orchestrator.py
echo ""

echo "----------------------------------------"
echo "Demo Completed Successfully "
echo "Validated questions stored in: data/validated_questions.json"

