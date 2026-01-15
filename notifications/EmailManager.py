import os
import aiosmtplib
from dotenv import load_dotenv
load_dotenv()

_email_password = os.getenv('APP_PASSWORD')

def check_email_source(source_email: str) -> bool:
    return True

async def login(smtp: aiosmtplib.SMTP, email) -> bool:
    try:
        await smtp.login(email, _email_password)
    except Exception as e:
        print(e)
        return False

    return True