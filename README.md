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
## Current Development Status

QueryPilot is currently under active development.

### Completed Milestones

- FastAPI application setup
- Root and health check endpoints
- SQLite relational database design
- Centralized database configuration
- Database connection and transaction management
- Database initialization and synthetic data seeding
- Business SQL query verification
- Automated database testing

### Database Architecture

QueryPilot uses a local SQLite database consisting of four interconnected tables:

| Table | Description |
|---|---|
| `customers` | Synthetic customer information |
| `products` | Product catalog and inventory |
| `orders` | Customer orders and their statuses |
| `order_items` | Individual purchased products and historical prices |

### Synthetic Dataset

- 100 synthetic customers
- 12 products across 3 categories
- 500 orders
- Randomly generated order items

All database records are synthetic. No real customer information is used.

Monetary values are stored as integers in paise to avoid floating-point precision issues.

### Database Setup

Initialize the database:

```bash
python -m app.database.init_db
```

Populate the database with synthetic data:

```bash
python -m app.database.seed
```

Execute reference business queries:

```bash
python -m app.database.verify_queries
```

### Running Tests

Run all automated tests:

```bash
python -m pytest -v
```

### Security and Privacy

- Generated database files are excluded from version control.
- Synthetic data is used for development and testing.
- Parameterized SQL statements are used for data insertion.
- Foreign key constraints are enforced.
- Automated tests use isolated temporary databases.
- No paid external APIs are currently required.

### Upcoming Milestone

Database schema introspection, followed by local LLM integration, SQL generation, SQL validation and safe read-only query execution.


### Database Schema Introspection

QueryPilot dynamically discovers approved database
tables, columns, data types, primary keys and
foreign key relationships.

The extracted metadata is represented using
Pydantic models and serialized into JSON for
future LLM integration.

Security measures include read-only database
access and table allowlisting.

Run schema introspection:

```bash
python -m app.services.schema_service
```

### Local LLM Integration

QueryPilot communicates with a locally hosted
Llama 3.2 model through Ollama's REST API.

The LLM client uses HTTPX and supports centralized
configuration, system prompts, inference parameters,
timeouts and structured error handling.

No paid external AI APIs are required.

Test local LLM connectivity:

```bash
python -m app.services.llm_client
```

### Natural Language to SQL Generation

QueryPilot uses schema-aware prompting and a
locally hosted Llama 3.2 model to convert natural
language business questions into SQLite queries.

The generation pipeline includes:

- Dynamic database schema retrieval
- Few-shot prompting
- Business rule grounding
- Natural language input validation
- SQL response processing
- Automated tests using mocked LLM responses

Test SQL generation:

```bash
python -m app.services.sql_generator
```

Generated SQL is currently returned as an
unvalidated candidate and is not automatically
executed against the database.

SQL validation and safe query execution will
be implemented in subsequent milestones.

### SQL Validation and Security

QueryPilot uses SQLGlot to parse AI-generated SQL
into Abstract Syntax Trees (ASTs).

The static validation layer includes:

- Single-statement SELECT enforcement
- Approved table allowlisting
- SQL function restrictions
- AST construct allowlisting
- Multiple-statement detection
- Query complexity restrictions
- Automated security-focused tests

Generated SQL remains untrusted until it passes
additional database-level execution safeguards.

Test the generation and validation pipeline:

```bash
python -m app.services.sql_validator
```

### Safe Read-Only SQL Execution

QueryPilot executes validated SQL through a
dedicated read-only SQLite connection.

The execution service includes:

- Database-level authorization
- Approved table and column allowlisting
- SQL function restrictions
- Query execution interruption
- Resource limits
- Result truncation
- Structured query results
- Sanitized error handling

Run the end-to-end natural language query pipeline:

```bash
python -m app.services.query_executor
```

### Interactive Frontend

QueryPilot provides a Streamlit-based dashboard
for querying synthetic business data using
natural language.

Features include:

- Natural language question input
- Generated SQL inspection
- Interactive results tables
- Bar and line chart visualization
- Result truncation notifications
- User-friendly error handling

Start the FastAPI backend:

```bash
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --no-access-log
```

In a separate terminal, start the frontend:

```bash
python -m streamlit run frontend/dashboard.py
```

Open http://127.0.0.1:8501 in your browser.

The application uses local inference and
read-only database access.

## SQL Assistant

QueryPilot provides two operating modes:

### Database Analytics

- Natural language questions against a SQLite database.
- Schema-aware SQL generation.
- SQL validation and read-only execution.
- Tabular results and interactive visualizations.

### SQL Assistant

- General-purpose natural language to SQL generation.
- No database connection required.
- Supports MySQL, PostgreSQL and SQLite.
- Useful for SQL learning, interview preparation and practice.
- Generated SQL is displayed without being executed.

### Limitations

- LLM-generated SQL may contain logical or syntactical errors.
- SQL Assistant examples should be reviewed before use.
- Database Analytics is limited to the built-in dataset.
- Model accuracy depends on the complexity of the question.