from collections import Counter
from time import perf_counter

from app.core.config import OLLAMA_MODEL
from app.services.sql_generator import generate_sql
from app.services.query_executor import execute_sql


BENCHMARK_CASES = [
    {
        "question": "How many customers are registered?",
        "expected_sql": "SELECT COUNT(*) FROM customers;"
    },
    {
        "question": "How many customers live in Hyderabad?",
        "expected_sql": """
            SELECT COUNT(*)
            FROM customers
            WHERE city = 'Hyderabad';
        """
    },
    {
        "question": "How many products are available in the database?",
        "expected_sql": "SELECT COUNT(*) FROM products;"
    },
    {
        "question": "How many orders have been completed?",
        "expected_sql": """
            SELECT COUNT(*)
            FROM orders
            WHERE status = 'COMPLETED';
        """
    },
    {
        "question": "Show each city and its number of customers.",
        "expected_sql": """
            SELECT city, COUNT(*)
            FROM customers
            GROUP BY city;
        """
    },
    {
        "question": "Show each product category and its product count.",
        "expected_sql": """
            SELECT category, COUNT(*)
            FROM products
            GROUP BY category;
        """
    },
    {
        "question": "What is the total revenue in paise from completed orders?",
        "expected_sql": """
            SELECT SUM(oi.quantity * oi.unit_price_paise)
            FROM order_items AS oi
            JOIN orders AS o
                ON oi.order_id = o.order_id
            WHERE o.status = 'COMPLETED';
        """
    },
    {
        "question": "Show each order status and its number of orders.",
        "expected_sql": """
            SELECT status, COUNT(*)
            FROM orders
            GROUP BY status;
        """
    }
]


def compare_results(expected, actual):

    if expected.truncated or actual.truncated:
        return False

    if len(expected.columns) != len(actual.columns):
        return False

    expected_rows = Counter(
        tuple(row) for row in expected.rows
    )

    actual_rows = Counter(
        tuple(row) for row in actual.rows
    )

    return expected_rows == actual_rows


def run_benchmark():

    total = len(BENCHMARK_CASES)

    correct = 0
    incorrect = 0
    failed = 0

    response_times = []

    print("=" * 60)
    print("QueryPilot AI Evaluation")
    print(f"Model: {OLLAMA_MODEL}")
    print(f"Total questions: {total}")
    print("=" * 60)

    for index, case in enumerate(BENCHMARK_CASES, start=1):

        question = case["question"]

        print(f"\nQuestion {index}: {question}")

        # Execute the known correct SQL
        expected = execute_sql(case["expected_sql"])

        start = perf_counter()

        try:
            generated_sql = generate_sql(question)

            print(f"\nGenerated SQL:\n{generated_sql}")

            actual = execute_sql(generated_sql)

            if compare_results(expected, actual):

                correct += 1
                print("Result: CORRECT")

            else:

                incorrect += 1
                print("Result: INCORRECT")

                print(f"Expected: {expected.rows}")
                print(f"Actual: {actual.rows}")

        except Exception as exc:

            failed += 1

            print(f"Result: FAILED ({type(exc).__name__})")

        finally:

            duration = perf_counter() - start

            response_times.append(duration)

            print(f"Response time: {duration:.2f} seconds")

    accuracy = (correct / total) * 100

    average_time = sum(response_times) / total

    failure_rate = (failed / total) * 100

    print("\n" + "=" * 60)
    print("BENCHMARK SUMMARY")
    print("=" * 60)

    print(f"Model: {OLLAMA_MODEL}")
    print(f"Total questions: {total}")
    print(f"Correct answers: {correct}")
    print(f"Incorrect answers: {incorrect}")
    print(f"Failed queries: {failed}")
    print(f"Execution accuracy: {accuracy:.2f}%")
    print(f"Failure rate: {failure_rate:.2f}%")
    print(f"Average response time: {average_time:.2f} seconds")


if __name__ == "__main__":
    run_benchmark()