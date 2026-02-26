import csv
from db import get_connection

BATCH_SIZE = 1000


def clean_record(record):
    """
    Convert CSV strings into proper types.
    Modify fields based on your dataset.
    """

    return (
        record.get("alert_id"),
        record.get("system_to"),
        record.get("severity"),
        float(record.get("score")) if record.get("score") else None,
        record.get("status"),
        record.get("created_at"),
        record.get("analyst")
    )


def load_data():

    # Load CSV
    with open("data.csv", newline="", encoding="utf-8") as f:

        reader = csv.DictReader(f)

        records = list(reader)

    print(f"Total records found: {len(records)}")

    conn = get_connection()

    cursor = conn.cursor()

    insert_query = """
    INSERT INTO alerts
    (alert_id,system_to, severity,status,analyst,score, created_at)
    VALUES (%s, %s,%s, %s, %s, %s, %s)
    """

    try:

        for i in range(0, len(records), BATCH_SIZE):

            batch = records[i:i+BATCH_SIZE]

            print(f"Inserting batch {i//BATCH_SIZE + 1}")

            for record in batch:

                values = clean_record(record)

                cursor.execute(insert_query, values)

            conn.commit()

        print("All data inserted successfully.")

    except Exception as e:

        conn.rollback()

        print("Error occurred:", e)

    finally:

        cursor.close()

        conn.close()


if __name__ == "__main__":

    load_data()