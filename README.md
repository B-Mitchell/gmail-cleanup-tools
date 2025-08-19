# 📧 Gmail Cleanup Tools  

This project provides two Python scripts for cleaning up Gmail mailboxes via **IMAP**.  
They help you free up space by deleting emails either by **content patterns** (sender/subject) or by **large size**.  

---

## 📂 Included Scripts  

1. **`gmail_content_cleanup.py`** → Delete emails by **sender** or **subject** patterns, with smart suggestions (e.g., newsletters, social, automated).  
2. **`gmail_size_cleanup.py`** → Find and remove **large emails** (default: over 300MB).  

---

## 🚀 Features  

### `gmail_content_cleanup.py`  
- 🔑 Connect securely to Gmail with IMAP  
- 📊 Get mailbox stats (total emails, folders)  
- 🔍 Search & preview emails by **sender** or **subject**  
- 🗑️ Delete selected emails in bulk  
- 🤖 Smart cleanup suggestions (e.g., promotions, social updates, automated alerts)  
- 📈 Progress bars via `tqdm`  

### `gmail_size_cleanup.py`  
- 📡 Scan Gmail inbox for **large emails**  
- 👀 Preview sender, subject, date, and size of biggest emails  
- 🗑️ Delete large emails interactively (with confirmation)  
- 📈 Progress bars for scanning & deletion  

---

## ⚙️ Requirements  

- Python **3.8+**  
- Gmail **App Password** (required, since Google blocks less-secure apps)  
- Dependencies:  

```bash
pip install -r requirements.txt

🔑 Setup

Enable IMAP in your Gmail account.

Generate a Gmail App Password:

Go to Google Account → Security

Under "Signing in to Google", enable 2-Step Verification

Create an App Password for "Mail" and "Windows" (or your OS).

Clone this repository and set up a virtual environment:

`git clone <repo-url>`
`cd email_cleaner`
`python -m venv venv`
`source venv/bin/activatev   # (Linux/macOS)
`venv\Scripts\activate`      # (Windows)
`pip install -r requirements.txt`


▶️ Usage
Run Content Cleanup
`python gmail_content_cleanup.py`


Enter your Gmail address and app password.

Choose cleanup options (search by sender/subject, or use suggestions).

Confirm before deletion.


Run Size Cleanup
`python gmail_size_cleanup.py`

Enter Gmail address & app password.

Scans for emails above 300MB (default).

Previews up to 10 largest emails.

Confirm to delete.