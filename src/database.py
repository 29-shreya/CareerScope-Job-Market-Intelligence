import mysql.connector
import pandas as pd

def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="YOUR_MYSQL_PASSWORD",
        database="careerscope"
    )

def get_skills():
    conn = get_connection()

    query = """
        SELECT skill, active_jobs,
               share_of_tech_jobs_pct
        FROM skill_demand
        ORDER BY active_jobs DESC
    """

    df = pd.read_sql(query, conn)
    conn.close()

    return df


def get_salaries():
    conn = get_connection()

    query = """
        SELECT group_type, group_name,
               stated_salaries, median_lpa
        FROM salary_statistics
    """

    df = pd.read_sql(query, conn)
    conn.close()

    return df