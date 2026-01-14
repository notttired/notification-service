import logging
import ssl
import smtplib
from unittest.mock import MagicMock, patch

from notifications.EmailManager import check_email_source, login
from notifications.util import get_default_email_notification, EmailNotification

logger = logging.getLogger(__name__)


def send(email: EmailNotification) -> bool:
    if not check_email_source(email.source):
        return False

    context = ssl.create_default_context()

    try:
        logger.info("Connecting to Gmail...")
        # Using SMTP_SSL on Port 465
        with smtplib.SMTP_SSL('smtp.gmail.com', 465, context=context) as smtp:
            login(smtp, email.source)
            logger.info("Login successful. Sending email...")
            smtp.send_message(email.to_email_message())
            logger.info(f"Success! Test email sent to {email.destination}")
    except Exception as e:
        logger.info(f"Error: {e}")
        return False

    return True

@patch('smtplib.SMTP_SSL', autospec=True)
def test_send(smtp):
    msg = get_default_email_notification()
    send(msg)

def send_email():
    msg = get_default_email_notification()
    send(msg)

if __name__ == '__main__':
    send_email()