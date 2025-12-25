"""
Gmail API CRUD Operations
Multi-account Gmail management with comprehensive CRUD operations
"""

import os
import base64
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

# Gmail API scopes - full access to all Gmail features
# Includes: read, send, delete, labels, filters, settings, vacation responder, forwarding
SCOPES = ['https://mail.google.com/']

class GmailCRUD:
    def __init__(self, credentials_file='json/client_secret.json', token_file='json/token.json'):
        """Initialize Gmail CRUD with authentication"""
        self.credentials_file = credentials_file
        self.token_file = token_file
        self.service = None
        self.authenticate()

    def authenticate(self):
        """Authenticate and create Gmail API service"""
        creds = None

        # Token file stores user's access and refresh tokens
        if os.path.exists(self.token_file):
            creds = Credentials.from_authorized_user_file(self.token_file, SCOPES)

        # If credentials don't exist or are invalid, get new ones
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                flow = InstalledAppFlow.from_client_secrets_file(
                    self.credentials_file, SCOPES)
                creds = flow.run_local_server(port=0)

            # Save credentials for future use
            with open(self.token_file, 'w') as token:
                token.write(creds.to_json())

        try:
            self.service = build('gmail', 'v1', credentials=creds)
            print("✓ Successfully authenticated with Gmail API")
        except HttpError as error:
            print(f"✗ An error occurred: {error}")
            self.service = None

    # ==================== READ Operations ====================

    def list_messages(self, max_results=10, query=''):
        """
        List messages from inbox

        Args:
            max_results: Maximum number of messages to retrieve
            query: Gmail search query (e.g., 'is:unread', 'from:example@gmail.com')

        Returns:
            List of message objects
        """
        try:
            results = self.service.users().messages().list(
                userId='me',
                maxResults=max_results,
                q=query
            ).execute()

            messages = results.get('messages', [])

            if not messages:
                print('No messages found.')
                return []

            print(f'Found {len(messages)} messages')
            return messages

        except HttpError as error:
            print(f'An error occurred: {error}')
            return []

    def get_message(self, msg_id):
        """
        Get full message details by ID

        Args:
            msg_id: Message ID

        Returns:
            Message object with full details
        """
        try:
            message = self.service.users().messages().get(
                userId='me',
                id=msg_id,
                format='full'
            ).execute()

            return message

        except HttpError as error:
            print(f'An error occurred: {error}')
            return None

    def search_messages(self, query):
        """
        Search for messages matching query

        Args:
            query: Gmail search query

        Returns:
            List of matching message objects
        """
        try:
            result = self.service.users().messages().list(
                userId='me',
                q=query
            ).execute()

            messages = []
            if 'messages' in result:
                messages.extend(result['messages'])

            # Handle pagination
            while 'nextPageToken' in result:
                page_token = result['nextPageToken']
                result = self.service.users().messages().list(
                    userId='me',
                    q=query,
                    pageToken=page_token
                ).execute()

                if 'messages' in result:
                    messages.extend(result['messages'])

            print(f'Found {len(messages)} messages matching query: {query}')
            return messages

        except HttpError as error:
            print(f'An error occurred: {error}')
            return []

    def get_message_details(self, msg_id):
        """
        Get formatted message details (subject, from, date, snippet)

        Args:
            msg_id: Message ID

        Returns:
            Dictionary with message details
        """
        try:
            message = self.get_message(msg_id)
            if not message:
                return None

            headers = message['payload']['headers']
            details = {
                'id': message['id'],
                'snippet': message.get('snippet', ''),
                'labels': message.get('labelIds', [])
            }

            # Extract common headers
            for header in headers:
                name = header['name']
                if name == 'Subject':
                    details['subject'] = header['value']
                elif name == 'From':
                    details['from'] = header['value']
                elif name == 'To':
                    details['to'] = header['value']
                elif name == 'Date':
                    details['date'] = header['value']

            return details

        except Exception as error:
            print(f'An error occurred: {error}')
            return None

    def get_message_body(self, msg_id):
        """
        Get full message body content (plain text and HTML)

        Args:
            msg_id: Message ID

        Returns:
            Dictionary with 'plain' and 'html' content
        """
        try:
            message = self.get_message(msg_id)
            if not message:
                return None

            payload = message['payload']
            body_data = {
                'plain': '',
                'html': ''
            }

            def decode_part(data):
                """Decode base64url encoded data"""
                if data:
                    return base64.urlsafe_b64decode(data).decode('utf-8', errors='replace')
                return ''

            def parse_parts(parts):
                """Recursively parse message parts"""
                for part in parts:
                    mime_type = part.get('mimeType', '')

                    # Check if part has nested parts (multipart)
                    if 'parts' in part:
                        parse_parts(part['parts'])

                    # Extract text content
                    elif mime_type == 'text/plain':
                        data = part.get('body', {}).get('data', '')
                        if data and not body_data['plain']:
                            body_data['plain'] = decode_part(data)

                    # Extract HTML content
                    elif mime_type == 'text/html':
                        data = part.get('body', {}).get('data', '')
                        if data and not body_data['html']:
                            body_data['html'] = decode_part(data)

            # Handle simple message (no parts)
            if 'body' in payload and payload['body'].get('data'):
                mime_type = payload.get('mimeType', '')
                data = payload['body'].get('data', '')

                if mime_type == 'text/plain':
                    body_data['plain'] = decode_part(data)
                elif mime_type == 'text/html':
                    body_data['html'] = decode_part(data)

            # Handle multipart message
            elif 'parts' in payload:
                parse_parts(payload['parts'])

            # If we only have HTML, provide it as plain too
            if not body_data['plain'] and body_data['html']:
                # Simple HTML to text conversion (strip tags)
                import re
                text = re.sub('<[^<]+?>', '', body_data['html'])
                text = re.sub(r'\n\s*\n', '\n\n', text)
                body_data['plain'] = text.strip()

            return body_data

        except Exception as error:
            print(f'An error occurred: {error}')
            return None

    def list_attachments(self, msg_id):
        """
        List all attachments in a message

        Args:
            msg_id: Message ID

        Returns:
            List of attachment metadata dictionaries
        """
        try:
            message = self.get_message(msg_id)
            if not message:
                return []

            attachments = []

            def extract_attachments(parts):
                """Recursively extract attachment info from parts"""
                for part in parts:
                    # Check for nested parts
                    if 'parts' in part:
                        extract_attachments(part['parts'])

                    # Check if part is an attachment
                    if part.get('filename'):
                        attachment_info = {
                            'filename': part['filename'],
                            'mimeType': part.get('mimeType', 'unknown'),
                            'size': part['body'].get('size', 0),
                            'attachmentId': part['body'].get('attachmentId', None)
                        }
                        attachments.append(attachment_info)

            payload = message['payload']

            # Handle multipart messages
            if 'parts' in payload:
                extract_attachments(payload['parts'])

            return attachments

        except Exception as error:
            print(f'An error occurred: {error}')
            return []

    def download_attachment(self, msg_id, attachment_id, filename, save_dir='.'):
        """
        Download a single attachment

        Args:
            msg_id: Message ID
            attachment_id: Attachment ID
            filename: Name to save the file as
            save_dir: Directory to save the file (default: current directory)

        Returns:
            Path to saved file or None if failed
        """
        try:
            # Create directory if it doesn't exist
            if not os.path.exists(save_dir):
                os.makedirs(save_dir)

            # Get attachment data
            attachment = self.service.users().messages().attachments().get(
                userId='me',
                messageId=msg_id,
                id=attachment_id
            ).execute()

            # Decode and save
            file_data = base64.urlsafe_b64decode(attachment['data'])
            file_path = os.path.join(save_dir, filename)

            with open(file_path, 'wb') as f:
                f.write(file_data)

            print(f'✓ Downloaded: {filename} ({len(file_data)} bytes)')
            return file_path

        except HttpError as error:
            print(f'✗ Failed to download {filename}: {error}')
            return None

    def download_all_attachments(self, msg_id, save_dir='./attachments'):
        """
        Download all attachments from a message

        Args:
            msg_id: Message ID
            save_dir: Directory to save attachments (default: ./attachments)

        Returns:
            List of downloaded file paths
        """
        try:
            attachments = self.list_attachments(msg_id)

            if not attachments:
                print('No attachments found in this message')
                return []

            downloaded_files = []

            print(f'Downloading {len(attachments)} attachment(s)...')

            for attachment in attachments:
                if attachment['attachmentId']:
                    file_path = self.download_attachment(
                        msg_id,
                        attachment['attachmentId'],
                        attachment['filename'],
                        save_dir
                    )
                    if file_path:
                        downloaded_files.append(file_path)

            print(f'✓ Downloaded {len(downloaded_files)} file(s) to {save_dir}')
            return downloaded_files

        except Exception as error:
            print(f'An error occurred: {error}')
            return []

    # ==================== CREATE Operations ====================

    def create_message(self, to, subject, body, attachments=None):
        """
        Create email message

        Args:
            to: Recipient email address
            subject: Email subject
            body: Email body text
            attachments: List of file paths to attach (optional)

        Returns:
            Encoded message ready to send
        """
        message = MIMEMultipart()
        message['to'] = to
        message['subject'] = subject

        msg_body = MIMEText(body)
        message.attach(msg_body)

        # Add attachments if provided
        if attachments:
            for file_path in attachments:
                if os.path.exists(file_path):
                    with open(file_path, 'rb') as f:
                        part = MIMEBase('application', 'octet-stream')
                        part.set_payload(f.read())
                        encoders.encode_base64(part)
                        part.add_header(
                            'Content-Disposition',
                            f'attachment; filename={os.path.basename(file_path)}'
                        )
                        message.attach(part)
                else:
                    print(f'Warning: Attachment not found: {file_path}')

        raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode()
        return {'raw': raw_message}

    def send_message(self, to, subject, body, attachments=None):
        """
        Send email message

        Args:
            to: Recipient email address
            subject: Email subject
            body: Email body text
            attachments: List of file paths to attach (optional)

        Returns:
            Sent message object
        """
        try:
            message = self.create_message(to, subject, body, attachments)
            sent_message = self.service.users().messages().send(
                userId='me',
                body=message
            ).execute()

            print(f'✓ Message sent successfully. Message ID: {sent_message["id"]}')
            return sent_message

        except HttpError as error:
            print(f'✗ An error occurred: {error}')
            return None

    # ==================== UPDATE Operations ====================

    def mark_as_read(self, msg_ids):
        """
        Mark messages as read

        Args:
            msg_ids: Single message ID or list of message IDs

        Returns:
            True if successful
        """
        if isinstance(msg_ids, str):
            msg_ids = [msg_ids]

        try:
            self.service.users().messages().batchModify(
                userId='me',
                body={
                    'ids': msg_ids,
                    'removeLabelIds': ['UNREAD']
                }
            ).execute()

            print(f'✓ Marked {len(msg_ids)} message(s) as read')
            return True

        except HttpError as error:
            print(f'✗ An error occurred: {error}')
            return False

    def mark_as_unread(self, msg_ids):
        """
        Mark messages as unread

        Args:
            msg_ids: Single message ID or list of message IDs

        Returns:
            True if successful
        """
        if isinstance(msg_ids, str):
            msg_ids = [msg_ids]

        try:
            self.service.users().messages().batchModify(
                userId='me',
                body={
                    'ids': msg_ids,
                    'addLabelIds': ['UNREAD']
                }
            ).execute()

            print(f'✓ Marked {len(msg_ids)} message(s) as unread')
            return True

        except HttpError as error:
            print(f'✗ An error occurred: {error}')
            return False

    def add_labels(self, msg_ids, label_ids):
        """
        Add labels to messages

        Args:
            msg_ids: Single message ID or list of message IDs
            label_ids: Single label ID or list of label IDs to add

        Returns:
            True if successful
        """
        if isinstance(msg_ids, str):
            msg_ids = [msg_ids]
        if isinstance(label_ids, str):
            label_ids = [label_ids]

        try:
            self.service.users().messages().batchModify(
                userId='me',
                body={
                    'ids': msg_ids,
                    'addLabelIds': label_ids
                }
            ).execute()

            print(f'✓ Added labels to {len(msg_ids)} message(s)')
            return True

        except HttpError as error:
            print(f'✗ An error occurred: {error}')
            return False

    def remove_labels(self, msg_ids, label_ids):
        """
        Remove labels from messages

        Args:
            msg_ids: Single message ID or list of message IDs
            label_ids: Single label ID or list of label IDs to remove

        Returns:
            True if successful
        """
        if isinstance(msg_ids, str):
            msg_ids = [msg_ids]
        if isinstance(label_ids, str):
            label_ids = [label_ids]

        try:
            self.service.users().messages().batchModify(
                userId='me',
                body={
                    'ids': msg_ids,
                    'removeLabelIds': label_ids
                }
            ).execute()

            print(f'✓ Removed labels from {len(msg_ids)} message(s)')
            return True

        except HttpError as error:
            print(f'✗ An error occurred: {error}')
            return False

    # ==================== DELETE Operations ====================

    def trash_messages(self, msg_ids):
        """
        Move messages to trash (recoverable)

        Args:
            msg_ids: Single message ID or list of message IDs

        Returns:
            True if successful
        """
        if isinstance(msg_ids, str):
            msg_ids = [msg_ids]

        try:
            for msg_id in msg_ids:
                self.service.users().messages().trash(
                    userId='me',
                    id=msg_id
                ).execute()

            print(f'✓ Moved {len(msg_ids)} message(s) to trash')
            return True

        except HttpError as error:
            print(f'✗ An error occurred: {error}')
            return False

    def delete_messages(self, msg_ids):
        """
        Permanently delete messages (batch operation)

        Args:
            msg_ids: Single message ID or list of message IDs

        Returns:
            True if successful
        """
        if isinstance(msg_ids, str):
            msg_ids = [msg_ids]

        try:
            self.service.users().messages().batchDelete(
                userId='me',
                body={'ids': msg_ids}
            ).execute()

            print(f'✓ Permanently deleted {len(msg_ids)} message(s)')
            return True

        except HttpError as error:
            print(f'✗ An error occurred: {error}')
            return False

    def untrash_messages(self, msg_ids):
        """
        Restore messages from trash

        Args:
            msg_ids: Single message ID or list of message IDs

        Returns:
            True if successful
        """
        if isinstance(msg_ids, str):
            msg_ids = [msg_ids]

        try:
            for msg_id in msg_ids:
                self.service.users().messages().untrash(
                    userId='me',
                    id=msg_id
                ).execute()

            print(f'✓ Restored {len(msg_ids)} message(s) from trash')
            return True

        except HttpError as error:
            print(f'✗ An error occurred: {error}')
            return False

    # ==================== Utility Methods ====================

    def list_labels(self):
        """
        Get all available labels

        Returns:
            List of label objects
        """
        try:
            results = self.service.users().labels().list(userId='me').execute()
            labels = results.get('labels', [])

            if not labels:
                print('No labels found.')
                return []

            print('Labels:')
            for label in labels:
                print(f"  - {label['name']} (ID: {label['id']})")

            return labels

        except HttpError as error:
            print(f'An error occurred: {error}')
            return []


if __name__ == '__main__':
    # Example usage
    print("=" * 60)
    print("Gmail API CRUD - Basic Operations Demo")
    print("=" * 60)

    # Initialize Gmail CRUD
    gmail = GmailCRUD()

    if gmail.service:
        print("\n--- Available Labels ---")
        gmail.list_labels()

        print("\n--- Recent Messages ---")
        messages = gmail.list_messages(max_results=5)

        if messages:
            print("\nDisplaying details of first message:")
            details = gmail.get_message_details(messages[0]['id'])
            if details:
                print(f"  From: {details.get('from', 'N/A')}")
                print(f"  Subject: {details.get('subject', 'N/A')}")
                print(f"  Date: {details.get('date', 'N/A')}")
                print(f"  Snippet: {details.get('snippet', 'N/A')[:100]}...")

        print("\n" + "=" * 60)
        print("Setup complete! You can now use the GmailCRUD class.")
        print("=" * 60)
