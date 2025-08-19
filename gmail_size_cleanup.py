import imaplib
import email
import getpass
from tqdm import tqdm   # ✅ progress bar

class GmailSizeCleanup:
    def __init__(self, email_address):
        self.email_address = email_address
        self.password = None
        self.mail = None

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
            return False

    def find_large_emails(self, folder="INBOX", size_limit_mb=300):
        print("🔍 Scanning for large mails > 300MB...")
        self.mail.select(folder)
        _, data = self.mail.search(None, "ALL")
        email_ids = data[0].split()

        large_emails = []
        for eid in tqdm(email_ids, desc="Scanning emails", unit="email"):
            _, msg_data = self.mail.fetch(eid, "(RFC822.SIZE)")
            if msg_data and msg_data[0]:
                try:
                    # Extract size in bytes
                    size_bytes = int(msg_data[0].decode().split()[-1].replace(")", ""))
                    size_mb = size_bytes / (1024 * 1024)
                    if size_mb > size_limit_mb:
                        large_emails.append((eid, size_mb))
                except Exception as e:
                    pass  # skip bad entries safely
        return large_emails

    def preview_large_emails(self, large_emails, limit=10):
        """Preview details of large emails"""
        print(f"\n📊 Found {len(large_emails)} emails above the size limit:")
        for i, (eid, size) in enumerate(large_emails[:limit], 1):
            _, data = self.mail.fetch(eid, "(RFC822)")
            msg = email.message_from_bytes(data[0][1])
            print(f"{i}. From: {msg.get('From','Unknown')}")
            print(f"   Subject: {msg.get('Subject','No Subject')}")
            print(f"   Date: {msg.get('Date','Unknown Date')}")
            print(f"   Size: {size:.2f} MB\n")

    def delete_emails(self, email_list, confirm=True):
        """Delete selected emails"""
        if not email_list:
            return 0
        if confirm and input(f"⚠️ Delete {len(email_list)} large emails? (yes/no): ").lower() != "yes":
            print("Cancelled.")
            return 0

        for eid, _ in tqdm(email_list, desc="Deleting emails", unit="email"):  # ✅ progress bar for delete too
            self.mail.store(eid, "+FLAGS", "\\Deleted")
        self.mail.expunge()
        print(f"✅ Deleted {len(email_list)} emails.")
        return len(email_list)

    def disconnect(self):
        if self.mail:
            self.mail.close()
            self.mail.logout()


def main():
    print("📧 Gmail Large Email Cleanup Tool\n" + "-"*40)
    email_address = input("Enter your Gmail address: ")
    cleanup = GmailSizeCleanup(email_address)
    if not cleanup.connect():
        return
    try:
        large_emails = cleanup.find_large_emails(size_limit_mb=300)
        cleanup.preview_large_emails(large_emails, limit=10)
        cleanup.delete_emails(large_emails)
    finally:
        cleanup.disconnect()


if __name__ == "__main__":
    main()



# import imaplib
# import email
# import getpass

# class GmailSizeCleanup:
#     def __init__(self, email_address):
#         self.email_address = email_address
#         self.password = None
#         self.mail = None

#     def connect(self):
#         """Connect to Gmail using IMAP"""
#         self.password = getpass.getpass("Enter your Gmail App Password: ")
#         try:
#             self.mail = imaplib.IMAP4_SSL('imap.gmail.com', 993)
#             self.mail.login(self.email_address, self.password)
#             print("✅ Connected to Gmail successfully!")
#             return True
#         except Exception as e:
#             print(f"❌ Connection failed: {e}")
#             return False

#     def find_large_emails(self, folder="INBOX", size_limit_mb=300):
#         print("scanning for large mails > 100mb...")
#         self.mail.select(folder)
#         _, data = self.mail.search(None, "ALL")
#         email_ids = data[0].split()

#         large_emails = []
#         for eid in email_ids:
#             _, msg_data = self.mail.fetch(eid, "(RFC822.SIZE)")
#             if msg_data and msg_data[0]:
#                 # Extract size in bytes
#                 size_bytes = int(msg_data[0].decode().split()[-1].replace(")", ""))
#                 size_mb = size_bytes / (1024 * 1024)
#                 if size_mb > size_limit_mb:
#                     large_emails.append((eid, size_mb))
#         return large_emails

#     def preview_large_emails(self, large_emails, limit=10):
#         """Preview details of large emails"""
#         print(f"\n📊 Found {len(large_emails)} emails above the size limit:")
#         for i, (eid, size) in enumerate(large_emails[:limit], 1):
#             _, data = self.mail.fetch(eid, "(RFC822)")
#             msg = email.message_from_bytes(data[0][1])
#             print(f"{i}. From: {msg.get('From','Unknown')}")
#             print(f"   Subject: {msg.get('Subject','No Subject')}")
#             print(f"   Date: {msg.get('Date','Unknown Date')}")
#             print(f"   Size: {size:.2f} MB\n")

#     def delete_emails(self, email_list, confirm=True):
#         """Delete selected emails"""
#         if not email_list:
#             return 0
#         if confirm and input(f"⚠️ Delete {len(email_list)} large emails? (yes/no): ").lower() != "yes":
#             print("Cancelled.")
#             return 0

#         for eid, _ in email_list:
#             self.mail.store(eid, "+FLAGS", "\\Deleted")
#         self.mail.expunge()
#         print(f"✅ Deleted {len(email_list)} emails.")
#         return len(email_list)

#     def disconnect(self):
#         if self.mail:
#             self.mail.close()
#             self.mail.logout()


# def main():
#     print("📧 Gmail Large Email Cleanup Tool\n" + "="*40)
#     email_address = input("Enter your Gmail address: ")
#     cleanup = GmailSizeCleanup(email_address)
#     if not cleanup.connect():
#         return
#     try:
#         large_emails = cleanup.find_large_emails(size_limit_mb=300)
#         cleanup.preview_large_emails(large_emails, limit=10)
#         cleanup.delete_emails(large_emails)
#     finally:
#         cleanup.disconnect()


# if __name__ == "__main__":
#     main()
