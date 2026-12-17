
from database import engine
from sql_validator import validate_sql
from sqlalchemy import text


def execute_query(query):

    # Step 1: Validate SQL
    is_valid, message = validate_sql(query)

    if not is_valid:
        return message

    try:
        # Step 2: Connect to PostgreSQL
        with engine.connect() as connection:

            # Step 3: Start a read-only transaction
            with connection.begin():

                connection.execute(
                    text("SET TRANSACTION READ ONLY")
                )

                # Step 4: Execute validated query
                result = connection.execute(text(query))

                # Step 5: Fetch results
                rows = result.fetchall()
                columns = result.keys()

                return columns, rows

    except Exception as error:
        return f"Database error: {error}"


if __name__ == "__main__":

    query = input("Enter SQL query: ")

    result = execute_query(query)

    if isinstance(result, tuple):
        columns, rows = result

        print(" | ".join(columns))

        for row in rows:
            print(row)
    else:
        print(result)
