import base64
import gzip
import json
from pathlib import Path

from sqlalchemy.orm import Session as DBSession

from .models import Project


def load_seed_projects() -> list[dict]:
    payload_path = Path(__file__).with_name("initial_projects.json.gz.b64")
    encoded = payload_path.read_text(encoding="ascii").strip()
    raw = gzip.decompress(base64.b64decode(encoded))
    records = json.loads(raw.decode("utf-8"))
    if not isinstance(records, list):
        raise ValueError("Initial EWPMS project data must be a JSON array")
    return records


def seed_initial_projects(db: DBSession) -> int:
    # Never overwrite an existing register. Seed only a genuinely empty database.
    if db.query(Project).count():
        return 0
    records = load_seed_projects()
    if not records:
        return 0
    db.add_all(Project(**record) for record in records)
    db.commit()
    return len(records)
