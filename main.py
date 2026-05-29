from fastapi import FastAPI
import mysql.connector
import os
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

conn = mysql.connector.connect(
    host=os.getenv("DB_HOST"),
    port=int(os.getenv("DB_PORT")),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    database=os.getenv("DB_NAME")
)

cursor = conn.cursor(dictionary=True)




# Create Table
cursor.execute("""
CREATE TABLE IF NOT EXISTS expenses(
    id INT PRIMARY KEY AUTO_INCREMENT,
    title VARCHAR(100),
    amount DECIMAL(10,2),
    category VARCHAR(100),
    expense_date DATE
)
""")

conn.commit()


# Home Route
@app.get("/")
def home():
    return {"message": "Expense Tracker API Running"}


# Add Expense
@app.post("/add_expense")
def add_expense(data: dict):

    title = data["title"]
    amount = data["amount"]
    category = data["category"]
    expense_date = data["expense_date"]

    cursor.execute(
        "INSERT INTO expenses(title, amount, category, expense_date) VALUES(%s,%s,%s,%s)",
        (title, amount, category, expense_date)
    )

    conn.commit()

    return {
        "message": "Expense Added Successfully"
    }

#get expenses
@app.get("/get_expenses")
def get_expenses():

    cursor.execute("SELECT * FROM expenses")
    data = cursor.fetchall()

    for i in data:
        i["amount"] = float(i["amount"])
        i["expense_date"] = str(i["expense_date"])

    return {
        "expenses": data
    }

# Update Expense
@app.put("/update_expense/{expense_id}")
def update_expense(expense_id: int, data: dict):

    title = data["title"]
    amount = data["amount"]
    category = data["category"]
    expense_date = data["expense_date"]

    cursor.execute(
        """
        UPDATE expenses
        SET title=%s, amount=%s, category=%s, expense_date=%s
        WHERE id=%s
        """,
        (title, amount, category, expense_date, expense_id)
    )

    conn.commit()

    return {
        "message": "Expense Updated Successfully"
    }



# Delete Expense
@app.delete("/delete_expense/{expense_id}")
def delete_expense(expense_id: int):

    cursor.execute(
        "DELETE FROM expenses WHERE id=%s",
        (expense_id,)
    )

    conn.commit()

    return {
        "message": "Expense Deleted Successfully"
    }

