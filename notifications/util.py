import os
from email.message import EmailMessage
from dataclasses import dataclass

from dotenv import load_dotenv
load_dotenv()

@dataclass(frozen=True, eq=True)
class EmailNotification:
    subject: str
    body: str
    source: str
    destination: str

    def to_email_message(self) -> EmailMessage:
        msg = EmailMessage()

        msg['From'] = self.source
        msg['To'] = self.destination
        msg['Subject'] = self.subject
        msg.set_content(self.body)

        return msg

def get_default_email_notification() -> EmailNotification:
    email_sender = os.getenv('EMAIL_SENDER')
    email_receiver = email_sender

    return EmailNotification(
        subject='Python SMTP Test',
        body='This is a test email sent from a Python script using environment variables.',
        source=email_sender,
        destination=email_receiver,
    )