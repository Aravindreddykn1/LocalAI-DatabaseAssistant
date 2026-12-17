
from ai_engine import generate_sql
from query_engine import execute_query
from tabulate import tabulate


def main():

    print("=" * 55)
    print("          LOCAL AI DATABASE ASSISTANT")
    print("=" * 55)

    while True:

        question = input("\nAsk your question (or type exit): ")

        if question.lower() == "exit":
            print("Goodbye!")
            break

        try:
            # Generate SQL
            sql = generate_sql(question)

            print("\nGenerated SQL:")
            print(sql)

            # Execute SQL
            result = execute_query(sql)

            print("\nDatabase Results:")

            if isinstance(result, tuple):

                columns, rows = result

                if rows:
                    print(tabulate(
                        rows,
                        headers=columns,
                        tablefmt="grid"
                    ))

                    print(f"\nTotal records: {len(rows)}")

                else:
                    print("No records found.")

            else:
                print(result)

        except Exception as error:
            print(f"Error: {error}")


if __name__ == "__main__":
    main()
