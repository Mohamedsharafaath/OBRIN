# OBRIN — AI Business Analyst

OBRIN is an AI-powered business analyst assistant that helps users explore business data through natural-language questions.

Instead of manually writing SQL queries, users can ask questions in plain English. OBRIN generates SQL, validates it, executes it against a PostgreSQL database, and uses AI to explain the results in a business-friendly way.

## Features

- **Natural Language to SQL:** Convert business questions into PostgreSQL queries.
- **SQL Validation:** Validate generated queries before execution.
- **Read-Only Database Access:** Database connections are configured for read-only transactions.
- **Business Insights:** Generate business summaries, insights, and recommendations.
- **Interactive Dashboard:** Explore business data through a Streamlit interface.
- **Conversation History:** Maintain context across questions in a conversation.
- **Query Error Handling:** Handle database errors and attempt SQL correction when appropriate.
- **Business Metrics:** Display revenue, sales, and active customer information.

## Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Database | PostgreSQL |
| AI Integration | OpenAI API |
| SQL Validation | SQLGlot |
| Interface | Streamlit |
| Database Connectivity | Psycopg |
| Environment Management | Python Dotenv |
| Version Control | Git and GitHub |

## Project Structure

```text
OBRIN/
│
├── app/
│   ├── assistant.py
│   └── assistant_service.py
│
├── core/
│   ├── ai_engine.py
│   ├── query_engine.py
│   ├── schema.py
│   └── sql_validator.py
│
├── db/
│   └── connection.py
│
├── ui/
│   └── obrin1.py
│
├── archive/
│
├── main.py
├── requirements.txt
├── .gitignore
└── README.md
```

## How It Works

1. The user asks a business question in natural language.
2. OBRIN uses AI to understand the question and generate a PostgreSQL query.
3. SQLGlot validates the generated query against the configured SQL safety rules.
4. The validated query is executed against PostgreSQL.
5. The query results are passed to the AI engine.
6. OBRIN explains the results in a clear, business-friendly format.

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Mohamedsharafaath/OBRIN.git
cd OBRIN
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it in Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root directory.

Add the following configuration:

```env
OPENAI_API_KEY=your_openai_api_key

DB_HOST=localhost
DB_PORT=5432
DB_NAME=your_database_name
DB_USER=your_database_user
DB_PASSWORD=your_database_password
```

Replace the example values with your actual credentials.

### 5. Run OBRIN

**Streamlit interface:**

```bash
python -m streamlit run ui/obrin1.py
```

**Terminal interface:**

```bash
python main.py
```

## Database

OBRIN currently uses a PostgreSQL database with the following tables:

### Customers

- customer_id
- customer_name
- city
- country
- email

### Sales

- sales_id
- customer_id
- product_name
- quantity
- revenue
- sale_date

## Example Questions

Users can ask questions such as:

- What is the total revenue?
- Which product generated the highest revenue?
- What percentage of revenue came from laptops?
- Show the top three customers by revenue.
- Which city generated the most revenue?
- What is the average order value?
- Give me an overview of my business.

## Security Considerations

- Database connections are configured for read-only transactions.
- SQL queries are validated before execution.
- Only configured database tables and SQL functions are permitted by the validator.
- Database query execution has a 10-second timeout.
- Sensitive credentials are stored in environment variables and excluded through `.gitignore`.

These safeguards are part of the current implementation and should not be considered a substitute for a comprehensive production security review.

## Project Status

OBRIN is currently under development.

The current version includes natural-language SQL generation, SQL validation, PostgreSQL integration, AI-powered result explanations, business insights, and a Streamlit interface.

Further development will focus on improving reliability, expanding analytical capabilities, and preparing the application for deployment.

## Author

**Mohamed Sharafath**

GitHub: https://github.com/Mohamedsharafaath

---

*Building OBRIN — Making business data easier to understand.*