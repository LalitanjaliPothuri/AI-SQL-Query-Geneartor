import re
from typing import List, Optional

DEPARTMENT_PATTERNS = [
    r"(?:in|at|from|for|working\s+in)\s+the\s+([a-zA-Z ]+?)\s+department\b",
    r"(?:in|at|from|for|working\s+in)\s+([a-zA-Z ]+?)\s+department\b",
    r"department\s+([a-zA-Z ]+?)\b",
]

LOCATION_PATTERNS = [
    r"(?:from|in|at)\s+the\s+([A-Z][a-zA-Z ]+?)\b",
    r"(?:from|in|at)\s+([A-Z][a-zA-Z ]+?)\b",
]

COMPARISON_PATTERNS = [
    (r"salary\s*(?:>=|=>|greater\s+than\s+or\s+equal\s+to|greater\s+than|above|over)\s*\$?(\d+)", ">="),
    (r"salary\s*(?:<=|=<|less\s+than\s+or\s+equal\s+to|less\s+than|below|under)\s*\$?(\d+)", "<="),
    (r"salary\s*>\s*\$?(\d+)", ">"),
    (r"salary\s*<\s*\$?(\d+)", "<"),
    (r"(?:earning|earns?|making|makes)\s*(?:more|above|over|greater\s+than)\s*\$?(\d+)", ">"),
    (r"(?:earning|earns?|making|makes)\s*(?:less|below|under|less\s+than)\s*\$?(\d+)", "<"),
]

AGE_COMPARISON_PATTERNS = [
    (r"age\s*(?:>=|=>|greater\s+than\s+or\s+equal\s+to|greater\s+than|above|over)\s*(\d+)", ">="),
    (r"age\s*(?:<=|=<|less\s+than\s+or\s+equal\s+to|less\s+than|below|under)\s*(\d+)", "<="),
    (r"age\s*>\s*(\d+)", ">"),
    (r"age\s*<\s*(\d+)", "<"),
    (r"age\s*(?:=|is|equals?)\s*(\d+)", "="),
]

LIMIT_PATTERNS = [
    r"top\s+(\d+)\b",
    r"first\s+(\d+)\b",
    r"limit\s+to\s+(\d+)\b",
    r"limit\s+(\d+)\b",
    r"(?:youngest|oldest)\s+(\d+)\b",
]

AGGREGATE_PATTERNS = {
    "avg_salary": [r"average\s+salary", r"avg\s+salary", r"mean\s+salary", r"avg\s+pay"],
    "total_salary": [r"total\s+salary", r"sum\s+salary", r"sum\s+of\s+salaries", r"payroll"],
    "dept_summary": [r"department\s+summary", r"department\s+breakdown", r"department\s+stats", r"department\s+statistics", r"summary\s+by\s+department"],
}

COUNT_PATTERNS = [
    r"\bcount\b",
    r"\bnumber\b",
    r"how\s+many\b",
]

DEFAULT_COLUMNS = ["id", "name", "age", "title", "department", "location", "salary"]
ALL_COLUMNS = ["id", "name", "age", "title", "department", "location", "email", "phone", "hire_date", "salary"]


def normalize_text(question: str) -> str:
    return re.sub(r"[\r\n\t]+", " ", question).strip()


def extract_columns(question: str) -> List[str]:
    question_lower = question.lower()
    columns = []

    keyword_map = {
        r"\b(?:id|ids)\b": "id",
        r"\b(?:name|names)\b": "name",
        r"\b(?:age|ages)\b": "age",
        r"\b(?:title|titles|position|positions|role|roles)\b": "title",
        r"\b(?:location|locations|city|cities|office)\b": "location",
        r"\b(?:email|emails|mail|address)\b": "email",
        r"\b(?:phone|mobile|contact|telephone|tel)\b": "phone",
        r"\b(?:hire date|hired|joining date|joined|hire_date)\b": "hire_date",
        r"\b(?:salary|salaries|pay|earning|earnings|compensation)\b": "salary",
        r"\b(?:department|departments|dept|depts)\b": "department",
    }

    for pattern, column in keyword_map.items():
        if re.search(pattern, question_lower):
            columns.append(column)

    explicit_only = bool(re.search(r"\b(?:only|just)\b", question_lower))

    if explicit_only and columns:
        return columns

    if re.search(r"\b(?:all|details|complete|full|information|info)\b", question_lower):
        return ALL_COLUMNS

    if columns:
        if "employees" in question_lower or "staff" in question_lower or "candidate" in question_lower:
            if columns == ["salary"]:
                return ["id", "name", "salary"]
            if columns == ["department"]:
                return ["id", "name", "department"]
            if columns == ["age"]:
                return ["id", "name", "age", "title", "department", "location", "salary"]
        return columns

    return DEFAULT_COLUMNS


def extract_department(question: str) -> Optional[str]:
    normalized = question.lower()

    for pattern in DEPARTMENT_PATTERNS:
        match = re.search(pattern, normalized)
        if match:
            department = match.group(1).strip()
            department = re.sub(r"\s+department$", "", department).strip()
            return department.title()

    return None


def extract_location(question: str) -> Optional[str]:
    normalized = question

    for pattern in LOCATION_PATTERNS:
        match = re.search(pattern, normalized)
        if match:
            location = match.group(1).strip()
            return location.title()

    return None


def extract_salary_condition(question: str) -> Optional[str]:
    normalized = question.lower()

    between_match = re.search(r"salary\s+between\s+\$?(\d+)\s+and\s+\$?(\d+)", normalized)
    if between_match:
        low, high = between_match.groups()
        return f"salary BETWEEN {low} AND {high}"

    for pattern, operator in COMPARISON_PATTERNS:
        match = re.search(pattern, normalized)
        if match:
            amount = match.group(1)
            return f"salary {operator} {amount}"

    return None


def extract_age_condition(question: str) -> Optional[str]:
    normalized = question.lower()

    if "age" not in normalized and "years old" not in normalized:
        return None

    between_match = re.search(r"age\s+between\s+(\d+)\s+and\s+(\d+)", normalized)
    if between_match:
        low, high = between_match.groups()
        return f"age BETWEEN {low} AND {high}"

    for pattern, operator in AGE_COMPARISON_PATTERNS:
        match = re.search(pattern, normalized)
        if match:
            amount = match.group(1)
            return f"age {operator} {amount}"

    if re.search(r"<\s*(\d+)", normalized):
        amount = re.search(r"<\s*(\d+)", normalized).group(1)
        return f"age < {amount}"
    if re.search(r">\s*(\d+)", normalized):
        amount = re.search(r">\s*(\d+)", normalized).group(1)
        return f"age > {amount}"
    if re.search(r"under\s+(\d+)\b", normalized):
        amount = re.search(r"under\s+(\d+)\b", normalized).group(1)
        return f"age < {amount}"
    if re.search(r"over\s+(\d+)\b", normalized):
        amount = re.search(r"over\s+(\d+)\b", normalized).group(1)
        return f"age > {amount}"

    return None


def extract_limit(question: str) -> Optional[int]:
    normalized = question.lower()
    for pattern in LIMIT_PATTERNS:
        match = re.search(pattern, normalized)
        if match:
            return int(match.group(1))
    return None


def is_count_query(question: str) -> bool:
    normalized = question.lower()
    return bool(re.search(r"\b(?:employees?|staff)\b", normalized) and any(re.search(pattern, normalized) for pattern in COUNT_PATTERNS))


def detect_aggregate(question: str) -> Optional[str]:
    normalized = question.lower()
    for agg_type, patterns in AGGREGATE_PATTERNS.items():
        if any(re.search(pattern, normalized) for pattern in patterns):
            return agg_type
    return None


def detect_order(question: str) -> Optional[str]:
    normalized = question.lower()
    if re.search(r"\b(?:youngest|lowest age|least age)\b", normalized):
        return "ASC"
    if re.search(r"\b(?:oldest|highest age)\b", normalized):
        return "DESC"
    if re.search(r"\b(?:highest|top|maximum|most\s+paid|richest)\b", normalized):
        return "DESC"
    if re.search(r"\b(?:lowest|bottom|minimum|least\s+paid|poorest|least)\b", normalized):
        return "ASC"
    return None


def build_where_clauses(question: str) -> List[str]:
    clauses = []
    department = extract_department(question)
    location = extract_location(question)
    salary_condition = extract_salary_condition(question)
    age_condition = extract_age_condition(question)

    if department:
        clauses.append(f"department LIKE '{department}%'")
    if location and not department:
        clauses.append(f"location LIKE '{location}%'")
    if salary_condition:
        clauses.append(salary_condition)
    if age_condition:
        clauses.append(age_condition)

    return clauses


def generate_sql(question: str) -> str:
    question = normalize_text(question)
    if not question:
        return "SELECT id, name, age, title, department, location, salary FROM employees LIMIT 10"

    columns = extract_columns(question)
    columns_str = ", ".join(columns)
    clauses = build_where_clauses(question)
    order_direction = detect_order(question)
    limit_value = extract_limit(question)
    aggregate_type = detect_aggregate(question)
    count_query = is_count_query(question)
    has_group_by_dept = bool(re.search(r"\bby\s+department\b|\bdepartment\s+by\b|\bper\s+department\b", question.lower()))

    if aggregate_type == "dept_summary":
        return (
            "SELECT department, COUNT(*) AS employee_count, AVG(salary) AS avg_salary, "
            "MIN(salary) AS min_salary, MAX(salary) AS max_salary "
            "FROM employees "
            "GROUP BY department "
            "ORDER BY employee_count DESC"
        )

    if aggregate_type == "avg_salary":
        if has_group_by_dept:
            return (
                "SELECT department, AVG(salary) AS average_salary, COUNT(*) AS employee_count "
                "FROM employees "
                "GROUP BY department "
                "ORDER BY average_salary DESC"
            )
        return "SELECT AVG(salary) AS average_salary FROM employees"

    if aggregate_type == "total_salary":
        if has_group_by_dept:
            return (
                "SELECT department, SUM(salary) AS total_salary, COUNT(*) AS employee_count "
                "FROM employees "
                "GROUP BY department "
                "ORDER BY total_salary DESC"
            )
        return "SELECT SUM(salary) AS total_salary FROM employees"

    if count_query:
        if has_group_by_dept:
            return (
                "SELECT department, COUNT(*) AS employee_count "
                "FROM employees "
                "GROUP BY department "
                "ORDER BY employee_count DESC"
            )
        if clauses:
            where_clause = " AND ".join(clauses)
            return f"SELECT COUNT(*) AS employee_count FROM employees WHERE {where_clause}"
        return "SELECT COUNT(*) AS employee_count FROM employees"

    if "department summary" in question.lower() or "department breakdown" in question.lower():
        return (
            "SELECT department, COUNT(*) AS employee_count, AVG(salary) AS avg_salary, "
            "MIN(salary) AS min_salary, MAX(salary) AS max_salary "
            "FROM employees "
            "GROUP BY department "
            "ORDER BY employee_count DESC"
        )

    sql = f"SELECT {columns_str} FROM employees"
    if clauses:
        sql += " WHERE " + " AND ".join(clauses)
    if order_direction:
        if re.search(r"\b(?:youngest|oldest|lowest age|highest age)\b", question.lower()):
            sql += f" ORDER BY age {order_direction}"
        else:
            sql += f" ORDER BY salary {order_direction}"
    if limit_value is not None:
        sql += f" LIMIT {limit_value}"

    return sql
