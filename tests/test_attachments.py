"""
Test script for attachment download feature
"""

from gmail_crud import GmailCRUD

def test_attachment_download():
    """Test attachment listing and downloading"""
    print("="*60)
    print("Testing Attachment Download")
    print("="*60)

    gmail = GmailCRUD()

    # Search for messages with attachments
    print("\n1. Searching for messages with attachments...")
    messages = gmail.search_messages('has:attachment')
    print(f"   Found {len(messages)} messages with attachments")

    if not messages:
        print("   No messages with attachments found")
        return

    # Test with first message
    msg_id = messages[0]['id']
    details = gmail.get_message_details(msg_id)

    print(f"\n2. Testing with message:")
    print(f"   Subject: {details.get('subject', 'No Subject')}")
    print(f"   From: {details.get('from', 'Unknown')}")

    # List attachments
    print("\n3. Listing attachments...")
    attachments = gmail.list_attachments(msg_id)

    if attachments:
        print(f"   Found {len(attachments)} attachment(s):")
        for i, att in enumerate(attachments, 1):
            size_kb = att['size'] / 1024
            print(f"   [{i}] {att['filename']}")
            print(f"       Type: {att['mimeType']}")
            print(f"       Size: {size_kb:.2f} KB")

        # Download all attachments
        print("\n4. Downloading all attachments...")
        downloaded = gmail.download_all_attachments(msg_id, save_dir='./test_downloads')

        if downloaded:
            print(f"\n   Successfully downloaded {len(downloaded)} file(s):")
            for file in downloaded:
                print(f"   - {file}")
    else:
        print("   No attachments found in this message")

    print("\n" + "="*60)
    print("Test Complete!")
    print("="*60)


if __name__ == '__main__':
    test_attachment_download()
