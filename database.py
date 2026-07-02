import sqlite3
import os

DB_FILE = "emails.db"

def init_db():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS jobs (
            job_id TEXT PRIMARY KEY,
            status TEXT,
            total_emails INTEGER,
            sent_emails INTEGER,
            failed_emails INTEGER
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS email_status (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            job_id TEXT,
            email_address TEXT,
            status TEXT,
            error_message TEXT,
            FOREIGN KEY(job_id) REFERENCES jobs(job_id)
        )
    """)
    conn.commit()
    conn.close()

def create_job(job_id, emails):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("INSERT INTO jobs (job_id, status, total_emails, sent_emails, failed_emails) VALUES (?, ?, ?, ?, ?)",
                   (job_id, 'running', len(emails), 0, 0))
    for email in emails:
        cursor.execute("INSERT INTO email_status (job_id, email_address, status) VALUES (?, ?, ?)",
                       (job_id, email, 'pending'))
    conn.commit()
    conn.close()

def update_email_status(job_id, email, status, error_message=None):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("UPDATE email_status SET status = ?, error_message = ? WHERE job_id = ? AND email_address = ?",
                   (status, error_message, job_id, email))
    
    if status == 'sent':
        cursor.execute("UPDATE jobs SET sent_emails = sent_emails + 1 WHERE job_id = ?", (job_id,))
    elif status == 'failed':
        cursor.execute("UPDATE jobs SET failed_emails = failed_emails + 1 WHERE job_id = ?", (job_id,))
    
    conn.commit()
    
    # Check if job is completed
    cursor.execute("SELECT total_emails, sent_emails, failed_emails FROM jobs WHERE job_id = ?", (job_id,))
    row = cursor.fetchone()
    if row and (row[1] + row[2] >= row[0]):
        cursor.execute("UPDATE jobs SET status = 'completed' WHERE job_id = ?", (job_id,))
    
    conn.commit()
    conn.close()

def get_job_status(job_id):
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM jobs WHERE job_id = ?", (job_id,))
    job_row = cursor.fetchone()
    
    if not job_row:
        conn.close()
        return None
        
    job = dict(job_row)
    cursor.execute("SELECT email_address, status, error_message FROM email_status WHERE job_id = ?", (job_id,))
    emails = [dict(row) for row in cursor.fetchall()]
    conn.close()
    
    job['emails'] = emails
    return job
