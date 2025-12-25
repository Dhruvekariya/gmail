"""
Gmail CRUD Examples
Demonstrates various operations with the Gmail API
"""

from gmail_crud import GmailCRUD


def example_read_operations():
    """Demonstrate READ operations"""
    print("\n" + "="*60)
    print("READ OPERATIONS")
    print("="*60)

    gmail = GmailCRUD()

    # List recent messages
    print("\n1. List 10 most recent messages:")
    messages = gmail.list_messages(max_results=10)
    for i, msg in enumerate(messages[:3], 1):
        details = gmail.get_message_details(msg['id'])
        print(f"\n  [{i}] {details.get('subject', 'No Subject')}")
        print(f"      From: {details.get('from', 'Unknown')}")
        print(f"      Date: {details.get('date', 'Unknown')}")
        print(f"      Snippet: {details.get('snippet', '')[:80]}...")

    # Search unread messages
    print("\n2. Search for unread messages:")
    unread_messages = gmail.search_messages('is:unread')
    print(f"   Found {len(unread_messages)} unread messages")

    # Search by sender
    print("\n3. Search messages from LinkedIn:")
    linkedin_messages = gmail.search_messages('from:linkedin.com')
    print(f"   Found {len(linkedin_messages)} messages from LinkedIn")

    # Search with attachment
    print("\n4. Search messages with attachments:")
    attachment_messages = gmail.search_messages('has:attachment')
    print(f"   Found {len(attachment_messages)} messages with attachments")

    # Read full email body
    print("\n5. Read full email body (not just snippet):")
    if messages:
        msg_id = messages[0]['id']
        body = gmail.get_message_body(msg_id)
        if body and body['plain']:
            print(f"   Full plain text body: {len(body['plain'])} characters")
            print(f"   Preview: {body['plain'][:200]}...")
            if body['html']:
                print(f"   HTML version also available: {len(body['html'])} characters")


def example_body_parsing():
    """Demonstrate email body parsing"""
    print("\n" + "="*60)
    print("EMAIL BODY PARSING")
    print("="*60)

    gmail = GmailCRUD()

    # Get a recent message
    messages = gmail.list_messages(max_results=1)
    if not messages:
        print("No messages found")
        return

    msg_id = messages[0]['id']
    details = gmail.get_message_details(msg_id)

    print(f"\nMessage: {details.get('subject', 'No Subject')}")
    print(f"From: {details.get('from', 'Unknown')}")

    # Get full body
    body = gmail.get_message_body(msg_id)

    if body:
        print("\n--- Plain Text Body ---")
        if body['plain']:
            lines = body['plain'].split('\n')
            print(f"Total lines: {len(lines)}")
            print(f"Total characters: {len(body['plain'])}")
            print("\nFirst 10 lines:")
            for i, line in enumerate(lines[:10], 1):
                print(f"  {i}. {line[:70]}{'...' if len(line) > 70 else ''}")
        else:
            print("No plain text content")

        print("\n--- HTML Body ---")
        if body['html']:
            print(f"HTML content available: {len(body['html'])} characters")
            print("You can save this to a file and open in a browser")
        else:
            print("No HTML content")


def example_attachment_download():
    """Demonstrate attachment downloading"""
    print("\n" + "="*60)
    print("ATTACHMENT DOWNLOAD")
    print("="*60)

    gmail = GmailCRUD()

    # Search for messages with attachments
    print("\n1. Finding messages with attachments...")
    messages = gmail.search_messages('has:attachment')
    print(f"   Found {len(messages)} messages")

    if not messages:
        print("   No messages with attachments found")
        return

    # Get first message with attachment
    msg_id = messages[0]['id']
    details = gmail.get_message_details(msg_id)

    print(f"\n2. Example message:")
    print(f"   Subject: {details.get('subject', 'No Subject')}")
    print(f"   From: {details.get('from', 'Unknown')}")

    # List attachments
    print("\n3. Listing attachments...")
    attachments = gmail.list_attachments(msg_id)

    if attachments:
        print(f"   Attachments ({len(attachments)}):")
        for i, att in enumerate(attachments, 1):
            size_kb = att['size'] / 1024
            print(f"   [{i}] {att['filename']} ({size_kb:.2f} KB)")

        print("\n4. Code to download all attachments:")
        print(f"""
    # Download all attachments from this message
    gmail.download_all_attachments('{msg_id}', save_dir='./downloads')

    # Or download specific attachment
    attachments = gmail.list_attachments('{msg_id}')
    if attachments:
        gmail.download_attachment(
            msg_id='{msg_id}',
            attachment_id=attachments[0]['attachmentId'],
            filename=attachments[0]['filename'],
            save_dir='./downloads'
        )
        """)
    else:
        print("   No attachments in this message")


def example_create_operation():
    """Demonstrate CREATE operation (sending email)"""
    print("\n" + "="*60)
    print("CREATE OPERATION (Send Email)")
    print("="*60)

    gmail = GmailCRUD()

    # Example: Send simple email
    print("\nExample: Send email to yourself")
    print("Code:")
    print("""
    gmail.send_message(
        to='your-email@gmail.com',
        subject='Test Email from Gmail API',
        body='This is a test email sent via Gmail API CRUD application.'
    )
    """)

    # Uncomment to actually send
    # gmail.send_message(
    #     to='your-email@gmail.com',
    #     subject='Test Email from Gmail API',
    #     body='This is a test email sent via Gmail API CRUD application.'
    # )


def example_update_operations():
    """Demonstrate UPDATE operations"""
    print("\n" + "="*60)
    print("UPDATE OPERATIONS")
    print("="*60)

    gmail = GmailCRUD()

    # Get some unread messages
    unread = gmail.search_messages('is:unread')

    if unread:
        msg_id = unread[0]['id']
        print(f"\n1. Working with message ID: {msg_id}")

        # Get message details
        details = gmail.get_message_details(msg_id)
        print(f"   Subject: {details.get('subject', 'No Subject')}")
        print(f"   Current labels: {details.get('labels', [])}")

        # Example operations (commented to avoid unwanted changes)
        print("\n2. Example operations (code only):")
        print(f"""
    # Mark as read
    gmail.mark_as_read('{msg_id}')

    # Mark as unread
    gmail.mark_as_unread('{msg_id}')

    # Add star
    gmail.add_labels('{msg_id}', 'STARRED')

    # Remove star
    gmail.remove_labels('{msg_id}', 'STARRED')
        """)
    else:
        print("\n  No unread messages to demonstrate with")


def example_delete_operations():
    """Demonstrate DELETE operations"""
    print("\n" + "="*60)
    print("DELETE OPERATIONS")
    print("="*60)

    gmail = GmailCRUD()

    print("\nExample delete operations (code only):")
    print("""
    # Move to trash (recoverable)
    gmail.trash_messages(msg_id)

    # Restore from trash
    gmail.untrash_messages(msg_id)

    # Permanently delete
    gmail.delete_messages(msg_id)

    # Batch operations
    gmail.trash_messages([msg_id1, msg_id2, msg_id3])
    """)


def example_advanced_queries():
    """Demonstrate advanced search queries"""
    print("\n" + "="*60)
    print("ADVANCED SEARCH QUERIES")
    print("="*60)

    gmail = GmailCRUD()

    queries = {
        'Unread from specific sender': 'is:unread from:linkedin.com',
        'Recent emails (last 7 days)': 'newer_than:7d',
        'Emails with attachments from last month': 'has:attachment newer_than:1m',
        'Starred and unread': 'is:starred is:unread',
        'Emails with subject containing "invoice"': 'subject:invoice',
        'Emails in inbox only': 'in:inbox',
        'Large emails (>5MB)': 'size:5000000',
    }

    print("\nSearch query examples:")
    for description, query in queries.items():
        results = gmail.search_messages(query)
        print(f"\n  {description}")
        print(f"    Query: '{query}'")
        print(f"    Results: {len(results)} messages")


def example_batch_operations():
    """Demonstrate batch operations"""
    print("\n" + "="*60)
    print("BATCH OPERATIONS")
    print("="*60)

    gmail = GmailCRUD()

    print("\nBatch operations allow you to work with multiple messages:")
    print("""
    # Get messages to process
    messages = gmail.search_messages('from:linkedin.com newer_than:7d')
    msg_ids = [msg['id'] for msg in messages]

    # Batch mark as read
    gmail.mark_as_read(msg_ids)

    # Batch add label
    gmail.add_labels(msg_ids, 'STARRED')

    # Batch trash
    gmail.trash_messages(msg_ids)

    # Batch delete
    gmail.delete_messages(msg_ids)
    """)


def main():
    """Run all examples"""
    print("="*60)
    print("Gmail API CRUD - Usage Examples")
    print("="*60)

    try:
        # Run examples
        example_read_operations()
        example_body_parsing()
        example_attachment_download()
        example_create_operation()
        example_update_operations()
        example_delete_operations()
        example_advanced_queries()
        example_batch_operations()

        print("\n" + "="*60)
        print("Examples completed!")
        print("="*60)

    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    main()
