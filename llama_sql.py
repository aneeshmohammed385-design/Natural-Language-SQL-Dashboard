
import requests


def generate_sql(question, schema):

    question_lower = question.lower()

    # HIGHEST CATEGORY SALES
    if "category" in question_lower and (
        "highest" in question_lower or "top" in question_lower
    ):

        return """
SELECT category, SUM(sales) AS total_sales
FROM sales
GROUP BY category
ORDER BY total_sales DESC
LIMIT 1
"""

    # LOWEST CATEGORY SALES
    if "category" in question_lower and (
        "lowest" in question_lower or "least" in question_lower
    ):

        return """
SELECT category, SUM(sales) AS total_sales
FROM sales
GROUP BY category
ORDER BY total_sales ASC
LIMIT 1
"""
    # CATEGORY-WISE QUANTITY
    if "category" in question_lower and "quantity" in question_lower:

        return """
SELECT category, SUM(quantity) AS total_quantity
FROM sales
GROUP BY category
"""
    # TOTAL QUANTITY SOLD
    if "quantity" in question_lower and (
        "total" in question_lower or "overall" in question_lower
    ):

        return """
SELECT SUM(quantity) AS total_quantity
FROM sales
"""
    # LOWEST PRODUCT QUANTITY
    if "quantity" in question_lower and (
        "lowest" in question_lower or "least" in question_lower
    ):

        return """
SELECT product, SUM(quantity) AS total_quantity
FROM sales
GROUP BY product
ORDER BY total_quantity ASC
LIMIT 1
"""

    # HIGHEST PRODUCT QUANTITY
    if "quantity" in question_lower and (
        "highest" in question_lower
        or "most" in question_lower
        or "top" in question_lower
    ):

        return """
SELECT product, SUM(quantity) AS total_quantity
FROM sales
GROUP BY product
ORDER BY total_quantity DESC
LIMIT 1
"""

    # LOWEST PRODUCT SALES
    if "product" in question_lower and (
        "lowest" in question_lower or "least" in question_lower
    ):

        return """
SELECT product, SUM(sales) AS total_sales
FROM sales
GROUP BY product
ORDER BY total_sales ASC
LIMIT 1
"""

    # HIGHEST PRODUCT SALES
    if "product" in question_lower and (
        "highest" in question_lower
        or "top" in question_lower
        or "best" in question_lower
    ):

        return """
SELECT product, SUM(sales) AS total_sales
FROM sales
GROUP BY product
ORDER BY total_sales DESC
LIMIT 1
"""

    # LLAMA AI SQL GENERATION
    url = "http://localhost:11434/api/generate"

    prompt = f"""
You are an expert DuckDB SQL generator.

Database schema:
{schema}

User question:
{question}

Rules:
1. Generate only one SELECT query.
2. Use only existing tables and columns.
3. Never invent tables or columns.
4. Return SQL only, without markdown.
"""

    response = requests.post(
        url,
        json={
            "model": "llama3.2:3b",
            "prompt": prompt,
            "stream": False
        },
        timeout=180
    )

    response.raise_for_status()

    return response.json()["response"].strip()
