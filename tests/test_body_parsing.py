"""
Test script for email body parsing feature
"""

from gmail_crud import GmailCRUD

def test_body_parsing():
    """Test the new get_message_body() function"""
    print("="*60)
    print("Testing Email Body Parsing")
    print("="*60)

    gmail = GmailCRUD()

    # Get a recent message
    print("\n1. Fetching recent messages...")
    messages = gmail.list_messages(max_results=3)

    if not messages:
        print("No messages found")
        return

    # Test with the first message
    msg_id = messages[0]['id']
    print(f"\n2. Testing with message ID: {msg_id}")

    # Get message details
    details = gmail.get_message_details(msg_id)
    print(f"\nSubject: {details.get('subject', 'No Subject')}")
    print(f"From: {details.get('from', 'Unknown')}")
    print(f"Date: {details.get('date', 'Unknown')}")

    # Get full message body
    print("\n3. Fetching full message body...")
    body = gmail.get_message_body(msg_id)

    if body:
        print("\n--- PLAIN TEXT BODY ---")
        if body['plain']:
            print(body['plain'][:500])  # First 500 chars
            if len(body['plain']) > 500:
                print(f"\n... (truncated, total length: {len(body['plain'])} chars)")
        else:
            print("(No plain text content)")

        print("\n--- HTML BODY ---")
        if body['html']:
            print(f"HTML content available: {len(body['html'])} chars")
            print("First 300 chars:")
            print(body['html'][:300])
        else:
            print("(No HTML content)")
    else:
        print("Failed to get message body")

    print("\n" + "="*60)
    print("Test Complete!")
    print("="*60)


if __name__ == '__main__':
    test_body_parsing()
