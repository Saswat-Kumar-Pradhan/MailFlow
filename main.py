import re
import uuid
from fastapi import FastAPI, BackgroundTasks, File, Form, UploadFile, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from contextlib import asynccontextmanager

from database import init_db, create_job, get_job_status
from mailer import send_emails_job, send_single_email

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield

app = FastAPI(lifespan=lifespan)

import os
os.makedirs("static/css", exist_ok=True)
os.makedirs("static/js", exist_ok=True)
os.makedirs("templates", exist_ok=True)

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

def extract_emails(text: str) -> list:
    email_regex = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
    emails = re.findall(email_regex, text)
    seen = set()
    result = []
    for e in emails:
        if e not in seen:
            seen.add(e)
            result.append(e)
    return result

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse("index.html", context={"request": request})

@app.post("/send")
async def send_emails(
    background_tasks: BackgroundTasks,
    host: str = Form(...),
    port: int = Form(...),
    username: str = Form(...),
    password: str = Form(...),
    subject: str = Form(...),
    message: str = Form(...),
    emails_text: str = Form(...),
    attachment: UploadFile = File(None)
):
    emails = extract_emails(emails_text)
    if not emails:
        return JSONResponse(status_code=400, content={"error": "No valid emails found in the input."})

    job_id = str(uuid.uuid4())
    create_job(job_id, emails)

    attachment_data = None
    attachment_name = None
    if attachment and attachment.filename:
        attachment_data = await attachment.read()
        attachment_name = attachment.filename

    background_tasks.add_task(
        send_emails_job,
        job_id, host, port, username, password, subject, message, emails, attachment_data, attachment_name
    )

    return {"job_id": job_id, "message": "Job started successfully.", "total_emails": len(emails)}

@app.post("/test-email")
async def test_email(
    host: str = Form(...),
    port: int = Form(...),
    username: str = Form(...),
    password: str = Form(...),
    subject: str = Form(...),
    message: str = Form(...),
    attachment: UploadFile = File(None)
):
    attachment_data = None
    attachment_name = None
    if attachment and attachment.filename:
        attachment_data = await attachment.read()
        attachment_name = attachment.filename

    success, result_msg = send_single_email(
        host, port, username, password, subject, message, username, attachment_data, attachment_name
    )
    
    if success:
        return {"message": "Test email sent successfully to " + username}
    else:
        return JSONResponse(status_code=500, content={"error": result_msg})

@app.get("/status/{job_id}")
async def get_status(job_id: str):
    status = get_job_status(job_id)
    if not status:
        return JSONResponse(status_code=404, content={"error": "Job not found"})
    return status