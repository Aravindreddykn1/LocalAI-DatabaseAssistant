# Local AI Database Assistant

Ask questions about a PostgreSQL database in plain English. The application uses a locally running Ollama model to translate a question into SQL, validates the generated SQL, executes approved queries against PostgreSQL, and displays the results in a Streamlit web interface.

> **Project status:** Learning / portfolio project. Review the security notes below before connecting it to any database containing important or sensitive data.

## Features

- Natural-language-to-SQL generation using Ollama and `qwen2.5:3b`.
- PostgreSQL database connectivity through SQLAlchemy.
- SQL parsing and validation with SQLGlot.
- SELECT-only query policy in the validator.
- PostgreSQL read-only transaction for query execution.
- Streamlit chat-style interface.
- Tabular results displayed with Pandas / Streamlit.
- Basic question classification intended to reject questions unrelated to the configured database schema.

## How it works

1. A user enters a question in the Streamlit interface.
2. `ai_engine.py` asks the local Ollama model whether the question relates to the database.
3. If classified as relevant, the model generates PostgreSQL SQL using the schema included in the prompt.
4. `sql_validator.py` parses the SQL with SQLGlot and allows only a single SELECT statement, while rejecting selected unsafe constructs.
5. `query_engine.py` executes the query inside a PostgreSQL read-only transaction.
6. `app.py` displays the generated SQL and returned records.

The question classifier and prompt are safeguards, not guarantees. The SQL validator and database permissions are the important enforcement layers.

## Architecture

```text
User question
     |
     v
app.py (Streamlit interface)
     |
     v
ai_engine.py
  |-- classify database relevance
  |-- generate PostgreSQL SELECT
     |
     v
sql_validator.py (SQLGlot validation)
     |
     v
query_engine.py
  |-- SQLAlchemy engine
  |-- PostgreSQL read-only transaction
     |
     v
PostgreSQL database
     |
     v
Pandas DataFrame / Streamlit results
```

## Project structure

```text
LocalAI-DatabaseAssistant/
├── app.py                 # Streamlit web application
├── main.py                # Optional terminal interface
├── ai_engine.py           # Question classification and SQL generation
├── sql_validator.py       # SQL parsing and safety checks
├── query_engine.py        # Validates and executes SQL
├── database.py            # SQLAlchemy engine and connection test
├── requirements.txt       # Python dependencies
├── .env                   # Local database credentials (do not commit)
├── .gitignore             # Files excluded from Git
└── README.md
```

## Requirements

- Windows, macOS, or Linux
- Python 3.11 recommended
- PostgreSQL server and a database
- Ollama installed and running locally
- The Ollama model `qwen2.5:3b`

Python 3.11 is recommended for a predictable package environment. Create a virtual environment before installing dependencies.

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/YOUR-USERNAME/LocalAI-DatabaseAssistant.git
cd LocalAI-DatabaseAssistant
```

Replace `YOUR-USERNAME` with your GitHub username and use your actual repository URL.

### 2. Create and activate a virtual environment

**Windows (Command Prompt):**

```bat
py -3.11 -m venv venv
venv\Scripts\activate
```

**macOS / Linux:**

```bash
python3.11 -m venv venv
source venv/bin/activate
```

### 3. Install Python dependencies

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 4. Install and start Ollama

Install Ollama from [https://ollama.com](https://ollama.com).

Download the model:

```bash
ollama pull qwen2.5:3b
```

Check that the model is available:

```bash
ollama list
```

Ollama must be running before you start the application. On Windows, the Ollama desktop application normally runs the local service.

### 5. Configure PostgreSQL

Create or use a PostgreSQL database and make sure the tables match the schema expected by `ai_engine.py`.

The current project prompt expects:

**`customers`**

| Column | Type |
|---|---|
| customer_id | INT, primary key |
| gender | VARCHAR |
| age | INT |
| city | VARCHAR |
| loyalty | VARCHAR |
| signup_date | DATE |

**`sales`**

| Column | Type |
|---|---|
| order_id | INT, primary key |
| order_date | DATE |
| customer_id | INT, foreign key |
| customer_name | VARCHAR |
| product_id | VARCHAR |
| product_name | VARCHAR |
| category | VARCHAR |
| quantity | INT |
| price | NUMERIC |
| payment | VARCHAR |
| order_status | VARCHAR |
| returned | BOOLEAN |

Relationship: `customers.customer_id = sales.customer_id`

Revenue is calculated as `quantity * price`.

If your actual tables or columns differ, update `DATABASE_SCHEMA` in `ai_engine.py` to match your database. The schema description in the prompt does not create tables.

### 6. Create your `.env` file

Create a file named `.env` in the project root:

```env
DB_USER=your_postgres_username
DB_PASSWORD=your_postgres_password
DB_HOST=localhost
DB_PORT=5432
DB_NAME=local_ai_db
```

Replace the example values with your own PostgreSQL connection details.

**Never commit `.env` or publish database credentials.** Keep `.env` out of Git using the supplied `.gitignore`.

### 7. Test the database connection

```bash
python database.py
```

The connection test should report that PostgreSQL connected successfully and show the counts from the `customers` and `sales` tables.

### 8. Start the Streamlit application

Run Streamlit using its command, not `python app.py`:

```bash
python -m streamlit run app.py
```

Open [http://localhost:8501](http://localhost:8501) in your browser.

To stop the server, press `Ctrl+C` in the terminal.

## Example questions

Try questions such as:

- How many customers are in the database?
- Show all customers from Bengaluru.
- Rank customers by age from highest to lowest.
- Show total revenue by product.
- Which product generated the highest revenue?
- Show sales by category.
- Find the top five customers by total spending.

The model may occasionally produce incorrect SQL. Check the generated SQL and returned results, especially for business-critical analysis.

## Running the terminal version

If `main.py` is included in your repository, you can also run:

```bash
python main.py
```

The Streamlit web application is started separately with:

```bash
python -m streamlit run app.py
```

## Security notes and limitations

This is a local learning project, not a production-ready database agent.

- **Use a dedicated read-only PostgreSQL account.** Grant it only `CONNECT`, schema `USAGE`, and `SELECT` permissions on the required tables. Do not use a database owner or administrator account for this application.
- The application also starts a read-only transaction before executing a query. Keep this protection enabled.
- SQLGlot validation is useful but is not a complete security boundary. PostgreSQL permissions must enforce what the application can access.
- A SELECT statement can still invoke database functions. A read-only account, restricted permissions, and careful review of allowed functions are important.
- Consider query timeouts, row limits, resource limits, and audit logging before any wider deployment.
- The LLM relevance classifier can incorrectly accept or reject a question. It is a convenience feature, not an authorization or security control.
- Do not connect this project to production or sensitive data without a security review.
- Do not expose the local Streamlit application or Ollama service publicly without appropriate authentication and network controls.

## Troubleshooting

### `ImportError: cannot import name 'get_connection'`

This project uses the SQLAlchemy `engine` defined in `database.py`. `query_engine.py` should import that engine rather than a `get_connection()` function.

### `Session state does not function when running a script without streamlit run`

Start the app with:

```bash
python -m streamlit run app.py
```

Do not start it with `python app.py`.

### SQL validation fails on Markdown code fences

The model may return SQL wrapped in Markdown such as ```` ```sql ````. `ai_engine.py` should strip code fences before sending SQL to the validator. The validator should still reject anything that is not a valid, permitted SQL statement.

### `AmbiguousColumn` from PostgreSQL

When two joined tables contain the same column name, qualify it with the table name or alias. For example, use `sales.customer_id` rather than an unqualified `customer_id`.

### Database connection failed

Check that PostgreSQL is running, `.env` exists in the project root, the credentials are correct, the port is correct, and the database exists.

### Ollama connection or model error

Make sure Ollama is running and the model is downloaded:

```bash
ollama pull qwen2.5:3b
ollama list
```

## GitHub publishing

Before pushing:

1. Confirm `.env` is not tracked by Git.
2. Do not include passwords, API keys, private datasets, database dumps, or personal information.
3. Include a small, synthetic sample dataset or schema setup script only if you want others to reproduce the project.
4. Test the documented setup steps from a clean environment.

Example commands:

```bash
git init
git add .
git status
```

Check the output of `git status` carefully. Make sure `.env` is not listed.

Then commit and push:

```bash
git commit -m "Initial commit: Local AI Database Assistant"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/LocalAI-DatabaseAssistant.git
git push -u origin main
```

If the repository already has a Git remote or commits, do not repeat `git init` or `git remote add`; use the existing repository setup.

## Future improvements

- Improve SQL generation and schema-aware validation.
- Add automatic recovery suggestions for SQL errors.
- Add query history and downloadable CSV exports.
- Add charts and visual analytics.
- Add follow-up questions with conversation context.
- Add tests for the validator and query engine.
- Add Docker support and deployment documentation.

## License

Choose a license before inviting others to reuse or distribute the project. For example, add an MIT `LICENSE` file if you want to release it under the MIT License.
