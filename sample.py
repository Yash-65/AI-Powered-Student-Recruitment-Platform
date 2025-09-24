import sqlite3
import pandas as pd

# Connect to the SQLite database
db_path = 'db.sqlite3'  # Update with the correct path to your database
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Read the 1000-row CSV data
csv_file_path = 'students.csv'  # Update with the correct path to the CSV file
data = pd.read_csv(csv_file_path)

# Insert data into the students_student table
for _, row in data.iterrows():
    cursor.execute("""
        INSERT INTO students_student (id, username, email, password, education, experience, skills, resume, portfolio_link)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        row['id'], row['username'], row['email'], row['password'],
        row['education'], row['experience'], row['skills'],
        row['resume'], row['portfolio_link']
    ))

# Commit the changes and close the connection
conn.commit()
conn.close()

print("Data successfully imported into students_student table.")
