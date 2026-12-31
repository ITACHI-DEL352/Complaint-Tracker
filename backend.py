from pathlib import Path
from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

app = FastAPI()
folder = Path(__file__).parent
app.mount("/static", StaticFiles(directory=folder / "static"), name="static")
records = []


class Entry(BaseModel):
    name: str
    issue: str


@app.get("/")
def home():
    return FileResponse(folder / "index.html")


@app.post("/complaints")
def submit(entry: Entry):
    record = entry.model_dump()
    if any(not value.strip() for value in record.values()):
        return {"message": "Complete all fields."}
    reference = f"CMP-{len(records) + 1:03d}"
    record["reference"] = reference
    record["status"] = "Open"  # upgrade: status
    records.append(record)
    return {"message": f"Complaint recorded. Reference: {reference}"}


@app.get("/complaints")
def all_complaints():
    return records


def find(reference):
    for record in records:
        if record["reference"] == reference.strip().upper():
            return record
    return None


@app.get("/complaints/{reference}")  # upgrade: search
def search(reference: str):
    record = find(reference)
    if record is None:
        return {"message": "Unknown reference."}
    return {"message": f"{record['reference']}: {record['issue']} ({record['status']})"}


@app.post("/complaints/{reference}/resolve")  # upgrade: resolve
def resolve(reference: str):
    record = find(reference)
    if record is None:
        return {"message": "Unknown reference."}
    record["status"] = "Resolved"
    return {"message": f"{record['reference']} is now Resolved."}