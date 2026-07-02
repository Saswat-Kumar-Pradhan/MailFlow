# MailFlow

Effortless, reliable, and elegant bulk email dispatching.

MailFlow is a minimalist web application built with Python (FastAPI) and vanilla HTML/CSS/JS. It allows you to reliably dispatch bulk emails with attachments to multiple recipients, while tracking progress in a sleek, animated UI.

## Features

- **4-Step Workflow:** Setup SMTP, compose your email, add recipients, and review before sending.
- **Smart Extraction:** Automatically extracts email addresses from any block of text (CSV, paragraphs, lists) on the client side.
- **Live Progress Dashboard:** Tracks the real-time sending status (Pending, Sent, Failed) for each individual recipient using a lightweight SQLite backend.
- **Testing Capabilities:** Instantly send a test email to your own address to verify formatting and attachments before starting a bulk job.
- **Minimalist Aesthetic:** Clean, professional, monochromatic design with CSS micro-animations.

## Prerequisites

- Python 3.9+
- An SMTP server (e.g., Gmail with App Passwords enabled, SendGrid, Amazon SES)

## Installation

1. **Clone the repository** (if applicable) and navigate to the project folder.
2. **Create a virtual environment:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```
3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

## Running the Application

1. **Start the FastAPI server:**
   ```bash
   uvicorn main:app --port 8000
   ```
2. **Access the UI:**
   Open your browser and navigate to `http://localhost:8000`

## Important Note on Passwords
When configuring the SMTP settings in the UI for services like Gmail, you **cannot** use your standard account password. You must generate an **App Password** from your Google Account settings and use that instead.
