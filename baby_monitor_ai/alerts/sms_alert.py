from twilio.rest import Client
from ..utils.logger import logger
import os

class SMSAlert:
    def __init__(self):
        self.account_sid = os.environ.get('TWILIO_ACCOUNT_SID', '')
        self.auth_token = os.environ.get('TWILIO_AUTH_TOKEN', '')
        self.from_phone = os.environ.get('TWILIO_PHONE_NUMBER', '')
        self.to_phone = os.environ.get('USER_PHONE_NUMBER', '')
        self.client = None
        self.enabled = False

        if self.account_sid and self.auth_token:
            try:
                self.client = Client(self.account_sid, self.auth_token)
                self.enabled = True
                logger.info("Twilio client initialized.")
            except Exception as e:
                logger.error(f"Failed to initialize Twilio client: {e}")

    def send_alert(self, message):
        """Sends an SMS alert if enabled."""
        if not self.enabled or not self.client:
            return

        try:
            self.client.messages.create(
                body=message,
                from_=self.from_phone,
                to=self.to_phone
            )
            logger.info(f"SMS sent: {message}")
        except Exception as e:
            logger.error(f"Failed to send SMS: {e}")

    def update_config(self, sid, token, from_number, to_number):
        """Updates configuration at runtime."""
        self.account_sid = sid
        self.auth_token = token
        self.from_phone = from_number
        self.to_phone = to_number
        
        try:
            self.client = Client(sid, token)
            self.enabled = True
            logger.info("Twilio configuration updated.")
        except Exception as e:
            logger.error(f"Failed to update Twilio config: {e}")
            self.enabled = False
