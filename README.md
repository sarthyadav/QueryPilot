# QueryPilot

QueryPilot is an AI-powered natural language to SQL
platform designed to make relational databases
accessible through natural language questions.

## Project Status

Under active development.

## Technology Stack

- Python
- FastAPI
- Uvicorn
- Pytest

## Planned Features

- Local LLM integration
- Schema-aware SQL generation
- SQL validation and security
- Read-only query execution
- Interactive analytics dashboard

## Local Setup

Create and activate a Python virtual environment.

Install dependencies:

    python -m pip install -r requirements.txt

Run the backend:

    python -m uvicorn app.main:app --reload

Run tests:

    python -m pytest -v