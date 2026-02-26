from fastapi import FastAPI
import pymysql
from db import get_connection

app = FastAPI()
ALLOWED_OPERATORS = [">=", "<=", ">", "<", "="]

def parse_filter(value: str):

    if not value:
        return None, None

    value = value.strip()

    for op in ALLOWED_OPERATORS:

        if value.startswith(op):

            number = value[len(op):].strip()

            if number:
                return op, number

    return None, None


@app.get("/")
def home():
    return {"message": "Security Alerts API is running"}
@app.get("/api/alerts")
def get_alerts(page: int = 1, limit: int = 10):
    offset = (page - 1) * limit

    conn = get_connection()
    cursor = conn.cursor(pymysql.cursors.DictCursor)

    query = """
    SELECT alert_id, system_to, severity, score, status, created_at, analyst
    FROM alerts
    ORDER BY created_at DESC
    LIMIT %s OFFSET %s
    """

    cursor.execute(query, (limit, offset))
    results = cursor.fetchall()

    cursor.close()
    conn.close()

    return results

@app.get("/api/alerts/search")
def search_alerts(
    alert_id: str = None,
    system_to: str = None,
    severity: str = None,
    score: str = None,
    status: str = None,
    analyst: str = None,
    created_at: str = None
):
    conn = get_connection()
    cursor = conn.cursor(pymysql.cursors.DictCursor)

    query = """
    SELECT system_to, severity, status, analyst,score, created_at
    FROM alerts
    WHERE 1=1
    """

    params = []

    if system_to:
        query += " AND system_to = %s"
        params.append(system_to)

    if severity:
        query += " AND severity = %s"
        params.append(severity)

    if status:    
        query += " AND status = %s"
        params.append(status)
    if analyst:    
        query += " AND analyst = %s"
        params.append(analyst)

    if score:
        op, val = parse_filter(score)
        if op in ALLOWED_OPERATORS:
            query += f" AND score {op} %s"
            params.append(float(val))

    if created_at:
        op, val = parse_filter(created_at)
        if op in ALLOWED_OPERATORS:
            query += f" AND created_at {op} %s"
            params.append(val)

    cursor.execute(query, params)
    results = cursor.fetchall()

    cursor.close()
    conn.close()

    return results
@app.get("/api/alerts/id")
def search_alerts(
    alert_id: str = None,
):
    conn = get_connection()
    cursor = conn.cursor(pymysql.cursors.DictCursor)

    query = """
    SELECT alert_id
    FROM alerts
    WHERE 1=1
    """

    params = []

    if alert_id:
        query += " AND alert_id = %s"
        params.append(alert_id)

    cursor.execute(query, params)
    results = cursor.fetchall()

    cursor.close()
    conn.close()

    return results
