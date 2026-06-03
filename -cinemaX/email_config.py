import os
from dotenv import load_dotenv
from fastapi_mail import ConnectionConfig

load_dotenv()

conf = ConnectionConfig(
    MAIL_USERNAME="mennaali5354@gmail.com",  
    MAIL_PASSWORD="PASSWORD",    
    MAIL_FROM="mennaali5354@gmail.com",   
    MAIL_PORT=587,
    MAIL_SERVER="smtp.gmail.com",
    MAIL_STARTTLS=True,
    MAIL_SSL_TLS=False,
)