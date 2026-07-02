import smtplib
import time
from email.message import EmailMessage
from database import update_email_status
import mimetypes

def send_emails_job(job_id, host, port, username, password, subject, message_body, emails, attachment_data=None, attachment_name=None):
    try:
        # Establish connection
        if port == 465:
            server = smtplib.SMTP_SSL(host, port)
        else:
            server = smtplib.SMTP(host, port)
            server.starttls()
            
        server.login(username, password)
    except Exception as e:
        # Connection failed, mark all as failed
        for email in emails:
            update_email_status(job_id, email, 'failed', f"Connection Error: {str(e)}")
        return

    for email in emails:
        try:
            msg = EmailMessage()
            msg['Subject'] = subject
            msg['From'] = username
            msg['To'] = email
            msg.set_content(message_body)
            
            if attachment_data and attachment_name:
                ctype, encoding = mimetypes.guess_type(attachment_name)
                if ctype is None or encoding is not None:
                    ctype = 'application/octet-stream'
                maintype, subtype = ctype.split('/', 1)
                
                msg.add_attachment(attachment_data, maintype=maintype, subtype=subtype, filename=attachment_name)
            
            server.send_message(msg)
            update_email_status(job_id, email, 'sent')
        except Exception as e:
            update_email_status(job_id, email, 'failed', str(e))
            
        # Small delay to prevent spamming the SMTP server
        time.sleep(1)
        
    try:
        server.quit()
    except:
        pass

def send_single_email(host, port, username, password, subject, message_body, recipient, attachment_data=None, attachment_name=None):
    try:
        if port == 465:
            server = smtplib.SMTP_SSL(host, port)
        else:
            server = smtplib.SMTP(host, port)
            server.starttls()
            
        server.login(username, password)
        
        msg = EmailMessage()
        msg['Subject'] = subject
        msg['From'] = username
        msg['To'] = recipient
        msg.set_content(message_body)
        
        if attachment_data and attachment_name:
            ctype, encoding = mimetypes.guess_type(attachment_name)
            if ctype is None or encoding is not None:
                ctype = 'application/octet-stream'
            maintype, subtype = ctype.split('/', 1)
            
            msg.add_attachment(attachment_data, maintype=maintype, subtype=subtype, filename=attachment_name)
        
        server.send_message(msg)
        server.quit()
        return True, "Email sent successfully"
    except Exception as e:
        return False, str(e)
