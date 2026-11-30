import pywhatkit
import time
import pyautogui

import sys
import os

if __name__ == "__main__":
    BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../"))
    if BASE_DIR not in sys.path:
        sys.path.append(BASE_DIR)

from Features.Communication.ContactsManager import ContactsManager


class WhatsAppBot:

    def __init__(self):
        self.contacts = ContactsManager()

    # -------------------------
    # SEND MESSAGE
    # -------------------------
    def send_message(self, name, message):
        name = name.lower().strip()

        contact = self.contacts.get_contact(name)

        if not contact:
            print("[WhatsApp] Contact not found")
            return

        phone = contact.get("phone")

        if not phone:
            print("[WhatsApp] No phone number found")
            return

        print(f"[WhatsApp] Sending message to {name}...")

        try:
            pywhatkit.sendwhatmsg_instantly(
                phone_no=phone,
                message=message,
                wait_time=10,
                tab_close=False
            )

            # Wait for WhatsApp Web to fully load
            time.sleep(10)

            # Send message
            pyautogui.press("enter")

            print("[WhatsApp] Message sent!")

        except Exception as e:
            print("[WhatsApp] Error:", e)


# -------------------------
# TEST
# -------------------------
if __name__ == "__main__":
    bot = WhatsAppBot()

    name = input("Enter contact name: ")
    message = input("Enter message: ")

    bot.send_message(name, message)