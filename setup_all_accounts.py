"""
Setup and authenticate all Gmail accounts
Run this once to authenticate all 7 accounts
"""

from gmail_multi_account import MultiAccountGmail

def main():
    print("="*60)
    print("Gmail Multi-Account Setup")
    print("Authenticating all 7 accounts...")
    print("="*60)

    multi = MultiAccountGmail()

    # Get all account names
    accounts = multi.config.get('accounts', {})

    print(f"\nFound {len(accounts)} accounts to authenticate:")
    for name, info in accounts.items():
        print(f"  • {name}: {info['email']}")

    print("\n" + "="*60)
    print("Starting authentication...")
    print("="*60)

    # Authenticate each account
    for i, (account_name, account_info) in enumerate(accounts.items(), 1):
        print(f"\n[{i}/{len(accounts)}] Authenticating: {account_name}")
        print(f"      Email: {account_info['email']}")
        print("-" * 40)

        try:
            # Get client (triggers authentication if needed)
            gmail = multi.get_account_client(account_name)

            if gmail and gmail.service:
                print(f"✓ Successfully authenticated: {account_name}")
            else:
                print(f"✗ Failed to authenticate: {account_name}")

        except Exception as e:
            print(f"✗ Error authenticating {account_name}: {e}")

    print("\n" + "="*60)
    print("Authentication Complete!")
    print("="*60)

    # List all accounts
    print("\nYour configured accounts:")
    multi.list_accounts()

    # Test unified inbox
    print("\n" + "="*60)
    print("Testing Unified Inbox...")
    print("="*60)

    try:
        all_messages = multi.list_all_messages(max_results=2)
        print(f"\n✓ Unified inbox working! Found {len(all_messages)} total messages")

        # Get unread count
        print("\n" + "="*60)
        print("Checking unread across all accounts...")
        print("="*60)
        total_unread = multi.get_unified_unread_count()

    except Exception as e:
        print(f"Error testing unified inbox: {e}")

    print("\n" + "="*60)
    print("Setup Complete!")
    print("="*60)
    print("\nYou can now use:")
    print("  python gmail_multi_account.py       # Demo")
    print("  python examples_multi_account.py    # Examples")
    print("\nOr import in your scripts:")
    print("  from gmail_multi_account import MultiAccountGmail")


if __name__ == '__main__':
    main()
