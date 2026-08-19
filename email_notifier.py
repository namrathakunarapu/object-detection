"""
email_notifier.py
------------------
Sends an email notification (with the offending screenshot attached) to
the team whenever an unwanted object is detected.
"""

import logging
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.image import MIMEImage

import config

logger = logging.getLogger(__name__)


def send_notification(object_name: str, confidence: float, timestamp: str, screenshot_path: str) -> bool:
    """
    Build and send an email alert.

    Args:
        object_name: detected class name, e.g. "cell phone"
        confidence: detection confidence, 0.0-1.0
        timestamp: human-readable timestamp string
        screenshot_path: path to the saved screenshot (bbox already drawn on it)

    Returns:
        True if the email was sent successfully, False otherwise.
    """
    if not config.SENDER_EMAIL or not config.SENDER_APP_PASSWORD:
        logger.error(
            "Email not configured. Set SENDER_EMAIL and SENDER_APP_PASSWORD "
            "environment variables. Skipping notification."
        )
        return False

    if not config.RECEIVER_EMAILS:
        logger.error("No RECEIVER_EMAILS configured. Skipping notification.")
        return False

    subject = f"[Alert] Unwanted object detected: {object_name}"
    body = (
        f"An unwanted object was detected in the office video feed.\n\n"
        f"Object:      {object_name}\n"
        f"Confidence:  {confidence:.2%}\n"
        f"Timestamp:   {timestamp}\n\n"
        f"See attached screenshot for details."
    )

    msg = MIMEMultipart()
    msg["From"] = config.SENDER_EMAIL
    msg["To"] = ", ".join(config.RECEIVER_EMAILS)
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "plain"))

    try:
        with open(screenshot_path, "rb") as f:
            img = MIMEImage(f.read())
            img.add_header(
                "Content-Disposition", "attachment", filename=screenshot_path.split("/")[-1]
            )
            msg.attach(img)
    except OSError as e:
        logger.warning("Could not attach screenshot (%s), sending text-only email: %s", screenshot_path, e)

    try:
        with smtplib.SMTP_SSL(config.SMTP_HOST, config.SMTP_PORT) as server:
            server.login(config.SENDER_EMAIL, config.SENDER_APP_PASSWORD)
            server.sendmail(config.SENDER_EMAIL, config.RECEIVER_EMAILS, msg.as_string())
        logger.info("Notification email sent for '%s' (confidence %.2f)", object_name, confidence)
        return True
    except smtplib.SMTPException as e:
        logger.error("Failed to send email: %s", e)
        return False
