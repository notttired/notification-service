from dotenv import load_dotenv
import os

_email_password = os.getenv('APP_PASSWORD')

def check_email_source(source_email: str) -> bool:
    return True

def login(smtp, email) -> bool:
    try:
        smtp.login(email, _email_password)
    except Exception as e:
        print(e)
        return False

    return True