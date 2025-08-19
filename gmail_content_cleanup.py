import imaplib
import email
import getpass
from tqdm import tqdm  # progress bar

class SimpleGmailCleanup:
    def __init__(self, email_address):
        self.email_address = email_address
        self.password = None
        self.mail = None

    def _id_str(self, eid):
        """Normalize IMAP ID to str for fetch/store."""
        return eid.decode() if isinstance(eid, (bytes, bytearray)) else str(eid)

    def connect(self):
        """Connect to Gmail using IMAP"""
        self.password = getpass.getpass("Enter your Gmail App Password: ")
        try:
            self.mail = imaplib.IMAP4_SSL('imap.gmail.com', 993)
            self.mail.login(self.email_address, self.password)
            print("✅ Connected to Gmail successfully!")
            return True
        except Exception as e:
            print(f"❌ Connection failed: {e}")
            print("\nTroubleshooting:\n1. Use an App Password\n2. Enable 2FA\n3. Generate at https://myaccount.google.com/apppasswords")
            return False

    def get_mailbox_info(self):
        self.mail.select('INBOX')
        _, data = self.mail.search(None, 'ALL')
        total_emails = len(data[0].split())
        _, folders = self.mail.list()
        print(f"\n📊 Total emails in INBOX: {total_emails}")
        print(f"Available folders: {len(folders)}")
        return total_emails

    def _search_emails(self, patterns, search_key="FROM", folder="INBOX"):
        """Helper: search emails by FROM or SUBJECT"""
        self.mail.select(folder)
        all_ids = []
        for pattern in tqdm(patterns, desc=f"Searching by {search_key}", ascii=True):
            _, ids = self.mail.search(None, f'{search_key} "{pattern}"')
            if ids and ids[0]:
                matches = ids[0].split()  # list of bytes IDs
                all_ids.extend(matches)
                tqdm.write(f"Found {len(matches)} emails with {search_key} pattern: {pattern}")
        # unique while preserving bytes
        return list(dict.fromkeys(all_ids))

    # ✅ missing wrappers (these were being called in main)
    def preview_cleanup_by_sender(self, patterns, folder="INBOX", limit=10):
        return self._search_emails(patterns, "FROM", folder)

    def preview_cleanup_by_subject(self, patterns, folder="INBOX", limit=10):
        return self._search_emails(patterns, "SUBJECT", folder)

    def preview_emails(self, email_list, limit=10):
        if not email_list:
            print("No emails to preview.")
            return 0
        print(f"\nPreview (first {limit} emails):\n" + "-"*80)
        total_size = 0
        for i, eid in enumerate(tqdm(email_list[:limit], desc="Fetching previews", ascii=True)):
            try:
                _, data = self.mail.fetch(self._id_str(eid), '(RFC822)')
                if not data or not data[0]:
                    tqdm.write(f"Skipped one message (empty fetch).")
                    continue
                msg_bytes = data[0][1]
                msg = email.message_from_bytes(msg_bytes)
                size_mb = len(msg_bytes) / (1024 * 1024)
                total_size += size_mb
                print(f"{i+1:2d}. From: {msg.get('From','Unknown')[:50]}")
                print(f"    Subject: {msg.get('Subject','No Subject')[:60]}")
                print(f"    Date: {msg.get('Date','Unknown Date')}")
                print(f"    Size: {size_mb:.2f}MB\n")
            except Exception as e:
                tqdm.write(f"Error reading email {i+1}: {e}")
        return total_size

    def delete_emails(self, email_list, folder='INBOX', confirm=True):
        if not email_list:
            return 0
        if confirm and input(f"\n⚠️ Delete {len(email_list)} emails? (yes/no): ").lower() != 'yes':
            print("Cancelled.")
            return 0
        self.mail.select(folder)
        for eid in tqdm(email_list, desc="Deleting emails", ascii=True):
            try:
                self.mail.store(self._id_str(eid), '+FLAGS', '\\Deleted')
            except Exception as e:
                tqdm.write(f"Error deleting email {self._id_str(eid)}: {e}")
        self.mail.expunge()
        print(f"✅ Deleted {len(email_list)} emails!")
        return len(email_list)

    def smart_cleanup_suggestions(self):
        print("\n🤖 Analyzing mailbox for cleanup opportunities...")
        suggestions = []
        categories = {
            "Promotional": ["newsletter", "unsubscribe", "promotion", "marketing", "noreply"],
            "Social": ["facebook", "twitter", "instagram", "linkedin", "youtube"],
            "Automated": ["notification", "alert", "digest", "report", "automated"]
        }
        for cat, patterns in categories.items():
            for p in tqdm(patterns, desc=f"Checking {cat}", ascii=True):
                ids = self._search_emails([p])
                if len(ids) > (10 if cat != "Social" else 5):
                    suggestions.append((cat, p, len(ids)))
        if suggestions:
            print("\n💡 Cleanup Suggestions:")
            for i, (cat, p, count) in enumerate(suggestions, 1):
                print(f"{i}. {cat}: Delete emails with '{p}' → {count} emails")
        else:
            print("Your mailbox looks pretty clean! 🎉")

    def disconnect(self):
        if self.mail:
            try:
                self.mail.close()
            except Exception:
                pass
            self.mail.logout()
            print("Disconnected from Gmail")


def main():
    print("📧 Simple Gmail Cleanup Tool\n" + "="*40)
    email_address = input("Enter your Gmail address: ")
    cleanup = SimpleGmailCleanup(email_address)
    if not cleanup.connect():
        return
    try:
        cleanup.get_mailbox_info()
        cleanup.smart_cleanup_suggestions()
        while True:
            print("\n" + "="*50)
            print("1. Preview emails by sender\n2. Delete emails by sender\n3. Preview emails by subject\n4. Delete emails by subject\n5. Show mailbox info & suggestions\n6. Exit")
            choice = input("\nEnter choice (1-6): ").strip()
            if choice in {"1","2"}:
                patterns = input("Sender patterns (comma-separated): ").split(',')
                emails = cleanup.preview_cleanup_by_sender([p.strip() for p in patterns if p.strip()])
                if emails: cleanup.preview_emails(emails, limit=10)
                if choice=="2": cleanup.delete_emails(emails)
            elif choice in {"3","4"}:
                patterns = input("Subject patterns (comma-separated): ").split(',')
                emails = cleanup.preview_cleanup_by_subject([p.strip() for p in patterns if p.strip()])
                if emails: cleanup.preview_emails(emails, limit=10)
                if choice=="4": cleanup.delete_emails(emails)
            elif choice=="5":
                cleanup.get_mailbox_info()
                cleanup.smart_cleanup_suggestions()
            elif choice=="6":
                break
            else:
                print("Invalid choice.")
    finally:
        cleanup.disconnect()


if __name__ == "__main__":
    main()