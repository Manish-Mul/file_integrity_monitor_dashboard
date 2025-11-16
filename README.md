# File Integrity Monitoring System (FIM)

    with Blockchain-Style Tamper Logging**

A lightweight yet powerful File Integrity Monitoring (FIM) tool built using Python, Watchdog, Flask, and SHA-256 hashing.
It detects changes in files in real time and logs them using a blockchain-style chained hash mechanism to prevent tampering.

This tool also includes a web dashboard for monitoring file events and supports optional content diff generation for modified files.

🚀 Features:

✅ Real-Time File Monitoring

Detects file creation, modification, deletion

Uses the Watchdog library for OS-level monitoring


🔐 Security: Blockchain-Style Tamper Logging

Every event is hashed using SHA-256

Chain hash makes logs tamper-evident



🧾 Integrity Checking

SHA-256 hash of every file at baseline

Automatic re-hash on updates



📊 Live Web Dashboard (Flask)

Displays all file events

Auto-refresh every 3 seconds


Shows:

Timestamp

Event type

Path

Old hash / New hash

Diff file content changes

Generates .diff files on modification

Shows exactly what changed

Useful for forensic analysis

📁 Project Structure
│── fim_monitor.py
│── db.json
│── diff/                  # auto-generated diffs
│── templates/
│     └── dashboard.html  
│── static/
│     └── styles.css
│── requirements.txt
│── README.md

🧩 Installation
1️⃣ Clone the repo
git clone https://github.com/Manish-Mul/file_integrity_monitor_dashboard.git
cd FIM-Monitor

2️⃣ Install required packages
pip install -r requirements.txt

▶️ How to Run
Start monitoring a folder
python fim_monitor.py -p demo_dir

Run with dashboard enabled
python fim_monitor.py -p demo_dir --web

Open the dashboard

In your browser:

http://127.0.0.1:5000


🧪 Testing the System

Create a test folder:

mkdir demo_dir

Start the monitoring tool:

python fim_monitor.py -p demo_dir --web


Perform file operations inside demo_dir:

Create files

Modify files

Delete files

Refresh or wait for dashboard auto-update → changes appear on UI.


🔒 Why This Is Cybersecurity Relevant?

Detects unauthorized modification → protects integrity

Helps identify malware/ransomware activity

Blockchain-style logs prevent tampering and log forgery


Useful for:

SOC teams

Forensic analysts

Server monitoring

DevOps auditing



🛠️ Technologies Used

Python

Watchdog — real-time OS file monitoring

Flask — dashboard backend

SHA-256 hashing

HTML, CSS, JS — UI

DiffLib (optional) — content change detection


🧭 Future Enhancements

Email/SMS alerts for critical file changes

Role-based access dashboard

Cloud log storage

File quarantine for malicious changes

Windows/Linux service mode



🤝 Contributing

Pull requests are welcome!
For major changes, please open an issue first to discuss what you’d like to change.


📝 License

This project is licensed under the MIT License.
