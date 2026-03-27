"""Quick test to verify Gmail API can fetch emails."""
from services.gmail_service import get_gmail_service, search_emails, get_email_detail

service = get_gmail_service()

# Test 1: Fetch all emails from last 24 hours
print("=== Test: newer_than:1d ===")
messages = search_emails(service, "newer_than:1d", max_results=10)
print(f"Found {len(messages)} messages")

for msg in messages:
    detail = get_email_detail(service, msg["id"])
    print(f"  From: {detail['sender']}")
    print(f"  Subject: {detail['subject']}")
    print(f"  Date: {detail['date']}")
    print(f"  Body preview: {detail['body_text'][:100]}...")
    print()

# Test 2: Try broader query if nothing found
if not messages:
    print("=== Test: newer_than:3d (broader) ===")
    messages = search_emails(service, "newer_than:3d", max_results=10)
    print(f"Found {len(messages)} messages")
    for msg in messages:
        detail = get_email_detail(service, msg["id"])
        print(f"  From: {detail['sender']}")
        print(f"  Subject: {detail['subject']}")
        print()

# Test 3: No query at all — just get latest emails
if not messages:
    print("=== Test: no query (latest emails) ===")
    results = service.users().messages().list(userId="me", maxResults=5).execute()
    msgs = results.get("messages", [])
    print(f"Found {len(msgs)} messages")
    for msg in msgs:
        detail = get_email_detail(service, msg["id"])
        print(f"  From: {detail['sender']}")
        print(f"  Subject: {detail['subject']}")
        print(f"  Date: {detail['date']}")
        print()
