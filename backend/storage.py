import json
import os
from datetime import datetime
from pathlib import Path

LOG_DIR = Path(__file__).resolve().parent / 'logs'
LOG_DIR.mkdir(exist_ok=True)
CONTACT_LOG = LOG_DIR / 'contact.log'
STORAGE_JSON = Path(__file__).resolve().parent / 'messages.json'

def append_log(entry: dict):
    ts = datetime.utcnow().isoformat() + 'Z'
    line = f"{ts} | {entry.get('ip','-')} | {entry.get('name','-')} | {entry.get('phone','-')} | {entry.get('message','-')}\n"
    with open(CONTACT_LOG, 'a', encoding='utf-8') as f:
        f.write(line)

def persist_message(entry: dict):
    # append to messages.json (create if missing)
    data = []
    if STORAGE_JSON.exists():
        try:
            data = json.loads(STORAGE_JSON.read_text(encoding='utf-8') or '[]')
        except Exception:
            data = []
    entry['_ts'] = datetime.utcnow().isoformat() + 'Z'
    data.append(entry)
    STORAGE_JSON.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding='utf-8')
