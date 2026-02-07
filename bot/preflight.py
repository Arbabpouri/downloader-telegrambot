import os

def main():
    session_dir = os.environ.get("SESSION_DIR", ".")
    session_name = os.environ.get("SESSION_NAME", "Downloader")
    session_path = os.path.join(session_dir, session_name + ".session")
    if os.path.exists(session_path):
        try:
            import sqlite3
            sqlite3.connect(session_path).close()
        except Exception:
            os.remove(session_path)
            print("Removed corrupted session file")

if __name__ == "__main__":
    main()
