from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware

import pandas as pd
import psycopg

from io import BytesIO

app = FastAPI()

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# PostgreSQL Connection
conn = psycopg.connect(
    host="localhost",
    dbname="MyDatabase",
    user="postgres",
    password="Shetty123@",
    port="5432"
)

# Home API
@app.get("/")
def home():
    return {"message": "API Working"}

# Upload Excel API
@app.post("/upload-employees")
async def upload_employees(file: UploadFile = File(...)):

    try:

        # Read uploaded file
        contents = await file.read()

        # Convert file to dataframe
        df = pd.read_excel(
            BytesIO(contents),
            engine="openpyxl"
        )

        cur = conn.cursor()

        inserted_count = 0

        # Loop rows
        for index, row in df.iterrows():

            cur.execute(
                """
                SELECT insert_employeedata(%s,%s,%s)
                """,
                (
                    str(row["employee_name"]),
                    str(row["department"]),
                    int(row["salary"])
                )
            )

            inserted_count += 1

        conn.commit()

        cur.close()

        return {
            "status": "success",
            "message": "Employees Uploaded Successfully",
            "rows_inserted": inserted_count
        }

    except Exception as e:

        conn.rollback()

        return {
            "status": "error",
            "message": str(e)
        }


# Get Employees API
@app.get("/employees")
def get_employees():

    cur = conn.cursor()

    cur.execute("""
        SELECT employee_id,
               employee_name,
               department,
               salary
        FROM employees
        ORDER BY employee_id
    """)

    rows = cur.fetchall()

    result = []

    for row in rows:

        result.append({
            "employee_id": row[0],
            "employee_name": row[1],
            "department": row[2],
            "salary": row[3]
        })

    cur.close()

    return result