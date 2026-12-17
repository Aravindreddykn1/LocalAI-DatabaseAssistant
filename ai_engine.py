
import ollama
import re

DATABASE_SCHEMA = """
Database: local_ai_db

Table: customers
Columns:
customer_id, gender, age, city, loyalty, signup_date

Table: sales
Columns:
order_id, order_date, customer_id, customer_name,
product_id, product_name, category, quantity,
price, payment, order_status, returned

Relationship:
customers.customer_id = sales.customer_id

Revenue = quantity * price
"""


def is_database_question(question):

    prompt = f"""
You are a database question classifier.

Database schema:
{DATABASE_SCHEMA}

User question:
{question}

Determine whether the question is directly related
to querying, analyzing, filtering, counting, ranking,
or summarizing the database.

Examples of VALID questions:
- Count all customers.
- Show customers from Bengaluru.
- Find total sales revenue.
- Which product sold the most?
- Rank customers by age.
- Compare sales by category.

Examples of INVALID questions:
- Who is Iron Man?
- Write a love story.
- Tell me a joke.
- What is the weather?
- Explain Python programming.

Return exactly one word:
VALID or INVALID

Do not explain.
"""

    response = ollama.chat(
        model="qwen2.5:3b",
        messages=[
            {"role": "user", "content": prompt}
        ],
        options={"temperature": 0}
    )

    result = response["message"]["content"].strip().upper()

    return result == "VALID"


def generate_sql(question):

    if not is_database_question(question):
        return None

    prompt = f"""
You are an expert PostgreSQL developer.

Convert the user question into PostgreSQL SELECT SQL.

DATABASE SCHEMA:
{DATABASE_SCHEMA}

USER QUESTION:
{question}

STRICT RULES:
1. Generate only SELECT queries.
2. Never generate INSERT, UPDATE, DELETE,
   DROP, CREATE, ALTER or TRUNCATE.
3. Use actual table and column names.
4. Qualify columns with table names when joining.
5. Avoid ambiguous column names.
6. Use GROUP BY for aggregate queries.
7. Revenue = SUM(quantity * price).
8. Use correct PostgreSQL syntax.
9. Return raw SQL only.
10. Never use Markdown formatting.
11. Do not explain the query.

SQL:
"""

    response = ollama.chat(
        model="qwen2.5:3b",
        messages=[
            {"role": "user", "content": prompt}
        ],
        options={"temperature": 0}
    )

    sql_query = response["message"]["content"].strip()

    # Remove Markdown code blocks
    sql_query = re.sub(
        r"^```(?:sql)?\s*|\s*```$",
        "",
        sql_query,
        flags=re.IGNORECASE
    ).strip()

    return sql_query


if __name__ == "__main__":

    question = input("Ask your database question: ")

    sql = generate_sql(question)

    if sql is None:
        print("\nInvalid question.")
        print("I can only answer questions related to your database.")
    else:
        print("\nGenerated SQL:")
        print(sql)
