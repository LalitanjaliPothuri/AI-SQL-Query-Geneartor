import sqlite3

connection = None

SAMPLE_EMPLOYEES = [
    (1, "Alice Johnson", 34, "Senior Engineer", "Engineering", "New York", "alice.johnson@example.com", "555-0101", "2018-05-12", 95000),
    (2, "Bob Smith", 29, "Software Engineer", "Engineering", "New York", "bob.smith@example.com", "555-0102", "2019-08-23", 88000),
    (3, "Carol White", 41, "Marketing Manager", "Marketing", "Chicago", "carol.white@example.com", "555-0103", "2016-02-17", 72000),
    (4, "David Brown", 36, "Sales Lead", "Sales", "Chicago", "david.brown@example.com", "555-0104", "2017-11-04", 61000),
    (5, "Emma Davis", 28, "Sales Representative", "Sales", "Los Angeles", "emma.davis@example.com", "555-0105", "2021-03-01", 68000),
    (6, "Frank Moore", 31, "DevOps Engineer", "Engineering", "New York", "frank.moore@example.com", "555-0106", "2020-07-30", 78000),
    (7, "Grace Lee", 27, "Marketing Specialist", "Marketing", "Chicago", "grace.lee@example.com", "555-0107", "2022-01-15", 71000),
    (8, "Hannah Clark", 39, "Customer Success Manager", "Customer Support", "Seattle", "hannah.clark@example.com", "555-0108", "2015-09-08", 54000),
    (9, "Ian Hall", 33, "Support Specialist", "Customer Support", "Seattle", "ian.hall@example.com", "555-0109", "2019-06-19", 56000),
    (10, "Jack Turner", 45, "Finance Director", "Finance", "New York", "jack.turner@example.com", "555-0110", "2014-12-02", 83000),
]


def initialize_database():
    global connection
    connection = sqlite3.connect(":memory:", check_same_thread=False)
    cursor = connection.cursor()
    cursor.execute(
        """
        CREATE TABLE employees (
            id INTEGER PRIMARY KEY,
            name TEXT,
            age INTEGER,
            title TEXT,
            department TEXT,
            location TEXT,
            email TEXT,
            phone TEXT,
            hire_date TEXT,
            salary INTEGER
        )
        """
    )
    cursor.executemany(
        "INSERT INTO employees (id, name, age, title, department, location, email, phone, hire_date, salary) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        SAMPLE_EMPLOYEES,
    )
    connection.commit()


def execute_sql(sql):
    if connection is None:
        initialize_database()

    try:
        cursor = connection.cursor()
        cursor.execute(sql)
        rows = cursor.fetchall()
        columns = [column[0] for column in cursor.description] if cursor.description else []

        return {
            "columns": columns,
            "rows": [list(row) for row in rows],
            "count": len(rows),
        }
    except sqlite3.Error as error:
        return {"error": str(error)}


initialize_database()
