"""
Gmail Multi-Account Examples
Demonstrates managing multiple Gmail accounts
"""

from gmail_multi_account import MultiAccountGmail


def example_setup():
    """Setup and configure multiple accounts"""
    print("\n" + "="*60)
    print("MULTI-ACCOUNT SETUP")
    print("="*60)

    multi = MultiAccountGmail()

    print("\n1. Add accounts programmatically:")
    print("""
    # Add your accounts
    multi.add_account(
        name='personal',
        email='your-personal@gmail.com',
        credentials_file='personal_creds.json'
    )

    multi.add_account(
        name='work',
        email='your-work@company.com',
        credentials_file='work_creds.json'
    )
    """)

    print("\n2. Or edit json/accounts_config.json manually:")
    print("""
    {
      "accounts": {
        "personal": {
          "email": "personal@gmail.com",
          "credentials_file": "personal_creds.json",
          "token_file": "token_personal.json"
        },
        "work": {
          "email": "work@company.com",
          "credentials_file": "work_creds.json",
          "token_file": "token_work.json"
        }
      },
      "default_account": "personal"
    }
    """)


def example_account_management():
    """Demonstrate account management"""
    print("\n" + "="*60)
    print("ACCOUNT MANAGEMENT")
    print("="*60)

    multi = MultiAccountGmail()

    # List all accounts
    print("\n1. List all accounts:")
    accounts = multi.list_accounts()

    # Switch accounts
    if len(accounts) > 1:
        print("\n2. Switch account:")
        multi.switch_account(accounts[1])


def example_unified_inbox():
    """Demonstrate unified inbox (all accounts together)"""
    print("\n" + "="*60)
    print("UNIFIED INBOX - All Emails from All Accounts")
    print("="*60)

    multi = MultiAccountGmail()

    # Get messages from ALL accounts
    print("\n1. List messages from all accounts:")
    all_messages = multi.list_all_messages(max_results=5)

    if all_messages:
        print(f"\nShowing {min(3, len(all_messages))} messages:")
        for i, msg in enumerate(all_messages[:3], 1):
            # Get details
            account = msg.get('_account', 'Unknown')
            email = msg.get('_account_email', 'Unknown')

            # Get from GmailCRUD
            gmail = multi.get_account_client(account)
            details = gmail.get_message_details(msg['id'])

            print(f"\n  [{i}] Account: {account} ({email})")
            print(f"      Subject: {details.get('subject', 'No Subject')}")
            print(f"      From: {details.get('from', 'Unknown')}")

    # Search across all accounts
    print("\n2. Search across all accounts:")
    print("   Example: Find all unread messages from all accounts")
    unread_all = multi.search_all_accounts('is:unread', max_results_per_account=10)
    print(f"   Total unread across all accounts: {len(unread_all)}")

    # Unified unread count
    print("\n3. Get unread count from all accounts:")
    total_unread = multi.get_unified_unread_count()


def example_per_account_operations():
    """Demonstrate per-account operations"""
    print("\n" + "="*60)
    print("PER-ACCOUNT OPERATIONS")
    print("="*60)

    multi = MultiAccountGmail()

    print("\n1. Read from specific account:")
    print("""
    # Switch to account
    multi.switch_account('personal')
    messages = multi.list_messages(max_results=10)

    # Or get client directly
    gmail_personal = multi.get_account_client('personal')
    messages = gmail_personal.list_messages(max_results=10)
    """)

    print("\n2. Send from specific account:")
    print("""
    # Switch to work account
    multi.switch_account('work')

    # Send email (uses current account = work)
    multi.send_message(
        to='client@company.com',
        subject='Project Update',
        body='...'
    )
    """)

    print("\n3. Delete from specific account:")
    print("""
    # Get work account client
    gmail_work = multi.get_account_client('work')

    # Delete old emails
    old_emails = gmail_work.search_messages('older_than:1y')
    gmail_work.trash_messages([m['id'] for m in old_emails])
    """)


def example_practical_workflows():
    """Practical multi-account workflows"""
    print("\n" + "="*60)
    print("PRACTICAL WORKFLOWS")
    print("="*60)

    multi = MultiAccountGmail()

    print("\n1. Morning Email Check - All Accounts:")
    print("""
    # Get unread count from all accounts
    total_unread = multi.get_unified_unread_count()

    # List recent unread from all accounts
    unread = multi.list_all_messages(max_results=10, query='is:unread')

    # Show by account
    for msg in unread:
        print(f"{msg['_account']}: {get_subject(msg)}")
    """)

    print("\n2. Save Invoices from All Accounts:")
    print("""
    # Search for invoices across all accounts
    invoices = multi.search_all_accounts('subject:invoice has:attachment')

    for msg in invoices:
        account = msg['_account']
        gmail = multi.get_account_client(account)

        # Download attachments
        gmail.download_all_attachments(
            msg['id'],
            save_dir=f'./invoices/{account}/'
        )
    """)

    print("\n3. Clean Up LinkedIn Emails from All Accounts:")
    print("""
    accounts = multi.list_accounts()

    for account_name in accounts:
        gmail = multi.get_account_client(account_name)

        # Find LinkedIn emails
        linkedin = gmail.search_messages('from:linkedin.com older_than:30d')

        # Archive them
        gmail.trash_messages([m['id'] for m in linkedin])
        print(f"{account_name}: Archived {len(linkedin)} LinkedIn emails")
    """)


def main():
    """Run all multi-account examples"""
    print("="*60)
    print("Gmail Multi-Account - Usage Examples")
    print("="*60)

    try:
        example_setup()
        example_account_management()
        example_unified_inbox()
        example_per_account_operations()
        example_practical_workflows()

        print("\n" + "="*60)
        print("Examples completed!")
        print("="*60)

    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    main()
