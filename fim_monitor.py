import os, sys, json, time, argparse, hashlib
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from datetime import datetime, UTC
from flask import Flask, render_template, jsonify, send_from_directory

DB_FILE = "db.json"
SNAPSHOT_DIR = "snapshots"

os.makedirs(SNAPSHOT_DIR, exist_ok=True)

app = Flask(__name__)

# HASH FUNCTION
def sha256_file(path):
    h = hashlib.sha256()
    try:
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(8192), b""):
                h.update(chunk)
        return h.hexdigest()
    except Exception:
        return None

# DB LOAD/SAVE
def load_db():
    if os.path.exists(DB_FILE):
        with open(DB_FILE, "r") as f:
            return json.load(f)
    return {"files": {}, "events": [], "last_chain": "0" * 64}

def save_db(db):
    tmp = DB_FILE + ".tmp"
    with open(tmp, "w") as f:
        json.dump(db, f, indent=2)
    os.replace(tmp, DB_FILE)

# BLOCKCHAIN-LIKE HASH CHAIN
def chain_hash(prev_hash, new_hash, timestamp):
    h = hashlib.sha256()
    h.update((prev_hash + str(new_hash) + timestamp).encode())
    return h.hexdigest()

# RECORD EVENT
def record_event(db, evt_type, filepath, old_hash, new_hash):
    ts = datetime.now(UTC).isoformat() + "Z"
    prev = db.get("last_chain", "0" * 64)
    ch = chain_hash(prev, new_hash or "NULL", ts)

    event = {
        "time": ts,
        "type": evt_type,
        "path": filepath,
        "old_hash": old_hash,
        "new_hash": new_hash,
        "prev_chain": prev,
        "chain_hash": ch
    }

    db["events"].append(event)
    db["last_chain"] = ch

    if len(db["events"]) > 1000:
        db["events"] = db["events"][-1000:]

    save_db(db)
    return event

# SNAPSHOT SAVE
def save_snapshots(filepath, old_content, new_content):
    safe_name = filepath.replace("/", "_").replace("\\", "_")
    dir_path = os.path.join(SNAPSHOT_DIR, safe_name)
    os.makedirs(dir_path, exist_ok=True)

    timestamp = datetime.now(UTC).isoformat().replace(":", "-") + "Z"

    # Save old version
    if old_content is not None:
        old_path = os.path.join(dir_path, f"old_{timestamp}.txt")
        with open(old_path, "w", encoding="utf-8", errors="ignore") as f:
            f.write(old_content)

    # Save new version
    if new_content is not None:
        new_path = os.path.join(dir_path, f"new_{timestamp}.txt")
        with open(new_path, "w", encoding="utf-8", errors="ignore") as f:
            f.write(new_content)

# INITIAL SCAN
def initial_scan(watch_path, db):
    for root, dirs, files in os.walk(watch_path):
        for fname in files:
            path = os.path.join(root, fname)
            rel = os.path.relpath(path, watch_path)
            h = sha256_file(path)
            db["files"].setdefault(
                rel, {"hash": h, "last_seen": datetime.now(UTC).isoformat() + "Z"}
            )
    save_db(db)

# FILE MONITORING HANDLER
class MonitorHandler(FileSystemEventHandler):
    def __init__(self, watch_path, db):
        super().__init__()
        self.watch_path = watch_path
        self.db = db

    def on_created(self, event):
        if event.is_directory:
            return
        path = event.src_path
        rel = os.path.relpath(path, self.watch_path)

        new_hash = sha256_file(path)

        # Save initial snapshot (new file only)
        try:
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                new_content = f.read()
        except:
            new_content = None

        save_snapshots(rel, None, new_content)

        self.db["files"][rel] = {
            "hash": new_hash,
            "last_seen": datetime.now(UTC).isoformat() + "Z",
        }

        record_event(self.db, "created", rel, None, new_hash)

    def on_modified(self, event):
        if event.is_directory:
            return

        path = event.src_path
        rel = os.path.relpath(path, self.watch_path)

        old_hash = self.db["files"].get(rel, {}).get("hash")

        # Read old & new content
        old_content = None
        if old_hash is not None:
            try:
                with open(path, "r", encoding="utf-8", errors="ignore") as f:
                    old_content = f.read()
            except:
                old_content = None

        new_hash = sha256_file(path)

        try:
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                new_content = f.read()
        except:
            new_content = None

        if new_hash != old_hash:
            save_snapshots(rel, old_content, new_content)

            self.db["files"][rel] = {
                "hash": new_hash,
                "last_seen": datetime.now(UTC).isoformat() + "Z",
            }

            record_event(self.db, "modified", rel, old_hash, new_hash)

    def on_deleted(self, event):
        if event.is_directory:
            return

        path = event.src_path
        rel = os.path.relpath(path, self.watch_path)

        old_hash = self.db["files"].get(rel, {}).get("hash")

        save_snapshots(rel, "FILE DELETED", None)

        if rel in self.db["files"]:
            del self.db["files"][rel]

        record_event(self.db, "deleted", rel, old_hash, None)

# FLASK ROUTES
@app.route("/")
def index():
    db = load_db()
    return render_template("dashboard.html", events=db["events"])

@app.route("/api/events")
def get_events():
    db = load_db()
    return jsonify(db["events"])

@app.route("/snapshots/<path:filename>")
def serve_snapshot(filename):
    directory = os.path.join(SNAPSHOT_DIR, filename.replace("/", "_"))
    return send_from_directory(directory, "")


# MAIN
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--path", "-p", required=True, help="Directory to monitor")
    parser.add_argument("--web", action="store_true", help="Run web dashboard")
    args = parser.parse_args()

    watch_path = os.path.abspath(args.path)

    if not os.path.isdir(watch_path):
        print("Invalid path:", watch_path)
        sys.exit(1)

    db = load_db()

    if not db.get("files"):
        print("Performing initial scan...")
        initial_scan(watch_path, db)

    # Run BOTH Flask + Watchdog together
    event_handler = MonitorHandler(watch_path, db)
    observer = Observer()
    observer.schedule(event_handler, watch_path, recursive=True)
    observer.start()

    print(f"Monitoring {watch_path} — Dashboard: http://127.0.0.1:5000")

    try:
        if args.web:
            app.run(debug=True, use_reloader=False)
        else:
            while True:
                time.sleep(1)
    finally:
        observer.stop()
        observer.join()

if __name__ == "__main__":
    main()
