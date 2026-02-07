import os
import shutil

def main():
    session_dir = os.environ.get("SESSION_DIR", ".")
    session_name = os.environ.get("SESSION_NAME", "Downloader")
    session_path = os.path.join(session_dir, session_name + ".session")
    if os.path.exists(session_path):
        try:
            if os.path.isfile(session_path):
                import sqlite3
                sqlite3.connect(session_path).close()
            else:
                raise OSError("session path is a directory")
        except Exception:
            if os.path.isdir(session_path):
                shutil.rmtree(session_path)
            else:
                os.remove(session_path)
            print("Removed corrupted session path")

if __name__ == "__main__":
    main()
