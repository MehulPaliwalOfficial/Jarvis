import os.path
import base64

import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../")))

from email.mime.text import MIMEText

from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

from Features.Communication.ContactsManager import ContactsManager


class Email:

    SCOPES = ['https://www.googleapis.com/auth/gmail.send']

    def __init__(self):
        self.contacts = ContactsManager()
        self.service = self._authenticate()

    # -------------------------
    # AUTHENTICATION (OAuth)
    # -------------------------
    def _authenticate(self):
        creds = None

        if os.path.exists('Data/token.json'):
            creds = Credentials.from_authorized_user_file('Data/token.json', self.SCOPES)

        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                flow = InstalledAppFlow.from_client_secrets_file(
                    'Data/credentials.json', self.SCOPES
                )
                creds = flow.run_local_server(port=0)

            with open('Data/token.json', 'w') as token:
                token.write(creds.to_json())

        return build('gmail', 'v1', credentials=creds)

    # -------------------------
    # CREATE MESSAGE
    # -------------------------
    def _create_message(self, to, subject, message_text):
        message = MIMEText(message_text)
        message['to'] = to
        message['subject'] = subject

        raw = base64.urlsafe_b64encode(message.as_bytes()).decode()
        return {'raw': raw}

    # -------------------------
    # SEND EMAIL
    # -------------------------
    def send(self, name, subject, message):
        name = name.lower().strip()

        contact = self.contacts.get_contact(name)

        if not contact:
            print("[Email] Contact not found")
            return False

        receiver_email = contact.get("email")

        if not receiver_email:
            print("[Email] No email for this contact")
            return False

        try:
            msg = self._create_message(receiver_email, subject, message)

            self.service.users().messages().send(
                userId="me",
                body=msg
            ).execute()

            print("[Email] Email sent successfully!")
            return True

        except Exception as e:
            print("[Email] Error:", e)
            return False


# -------------------------
# TEST
# -------------------------
if __name__ == "__main__":
    bot = Email()

    name = input("Enter contact name: ")
    subject = input("Enter subject: ")
    message = input("Enter message: ")

    bot.send(name, subject, message)