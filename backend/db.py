# backend/db.py
from pymongo import MongoClient
from datetime import datetime
import os
from bson import ObjectId

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
DB_NAME = os.getenv("MONGO_DB", "health_db")
COLL_NAME = os.getenv("MONGO_COLL", "patients")

client = MongoClient(MONGO_URI)
db = client[DB_NAME]
patients_coll = db[COLL_NAME]

def insert_patient_record(record: dict) -> str:
    """Insert a record dict (adds created_at) and return inserted id string."""
    record_copy = dict(record)
    record_copy.setdefault("created_at", datetime.utcnow().isoformat())
    result = patients_coll.insert_one(record_copy)
    return str(result.inserted_id)

def get_all_patients(limit: int = 1000) -> list:
    """Return list of patient docs (without _id object)."""
    docs = list(patients_coll.find().sort("created_at", -1).limit(limit))
    for d in docs:
        d["id"] = str(d.pop("_id"))
    return docs

def find_patient_by_id(pid):
    try:
        oid = ObjectId(pid)  # convert string to ObjectId
    except Exception:
        return None
    return patients_coll.find_one({"_id": oid})


# def insert_many_patients(patients):
#     """Insert multiple patient records."""
#     if patients:
#         patients_collection.insert_many(patients)

# def get_all_patients():
#     """Retrieve all patients as list of dicts."""
#     return list(patients_collection.find({}, {"_id": 0}))  # hide _id

# def clear_patients():
#     """Delete all patient records."""
#     patients_collection.delete_many({})
