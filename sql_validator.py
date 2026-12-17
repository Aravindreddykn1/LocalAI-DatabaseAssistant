
import sqlglot
from sqlglot import exp


def validate_sql(query):

    try:
        statements = sqlglot.parse(query, read="postgres")

        # Check for empty or multiple statements
        if not statements or len(statements) != 1:
            return False, "Only one SQL statement is allowed."

        statement = statements[0]

        # Allow only SELECT statements
        if not isinstance(statement, exp.Select):
            return False, "Only SELECT queries are allowed."

        # Block SELECT INTO
        if statement.args.get("into"):
            return False, "SELECT INTO is not allowed."

        # Block row-locking clauses
        if statement.args.get("locks"):
            return False, "Locking clauses are not allowed."

        # Block dangerous operations anywhere in the query
        dangerous = (
            exp.Insert,
            exp.Update,
            exp.Delete,
            exp.Drop,
            exp.Create,
            exp.Alter,
            exp.Command
        )

        for operation in dangerous:
            if next(statement.find_all(operation), None) is not None:
                return False, "Unsafe SQL operation detected."

        return True, "SQL query is valid."

    except Exception as error:
        return False, f"SQL validation failed: {error}"
