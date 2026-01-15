import logging
import os
import ssl
import asyncio
import aiosmtplib
from unittest.mock import MagicMock, patch

from aiosmtplib import smtp

from notifications.EmailManager import check_email_source, login
from notifications.util import get_default_email_notification, EmailNotification

logger = logging.getLogger(__name__)

MODE=os.getenv('MODE')
EMAIL_HOST=os.getenv('GMAIL_HOST') if MODE == 'PROD' else os.getenv('TEST_HOST')
EMAIL_PORT=int(os.getenv('GMAIL_PORT')) if MODE == 'PROD' else int(os.getenv('TEST_PORT'))
logger.info(f"MODE {MODE}")
logger.info(f"EMAIL_HOST {EMAIL_HOST}")
logger.info(f"EMAIL_PORT {EMAIL_PORT}")

async def send(email: EmailNotification) -> bool:
    if not check_email_source(email.source):
        return False

    try:
        logger.info("Connecting to mail...")

        smtp_ctx = None
        if MODE == 'PROD':
            smtp_ctx = aiosmtplib.SMTP(hostname=EMAIL_HOST, port=EMAIL_PORT, use_tls=True)
            logger.info("Login successful. Sending email...")
        elif MODE == 'DEV':
            smtp_ctx = aiosmtplib.SMTP(hostname=EMAIL_HOST, port=EMAIL_PORT)

        async with smtp_ctx:
            if MODE == 'PROD':
                await login(smtp_ctx, email.source)
            await smtp_ctx.send_message(email.to_email_message())
            logger.info(f"Success! Test email sent to {email.destination}")

    except Exception as e:
        logger.info(f"Error: {e}")
        return False

    return True

@patch('smtplib.SMTP_SSL', autospec=True)
def test_send(smtp):
    msg = get_default_email_notification()
    send(msg)

async def send_email():
    msg = get_default_email_notification()
    await send(msg)

if __name__ == '__main__':
    import logging
    logging.basicConfig(level=logging.DEBUG)

    asyncio.run(send_email())