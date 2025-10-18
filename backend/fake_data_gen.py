# backend/fake_data_gen.py
import random
import json
from faker import Faker
from db import insert_many_patients, clear_patients

fake = Faker()

def generate_fake_data(n=10000):
    patients = []
    for _ in range(n):
        patients.append({
            "name": fake.name(),
            "gender": random.choice(["Male", "Female"]),
            "age": random.randint(1, 100),
            "weight": round(random.uniform(40, 120), 1),
            "height": round(random.uniform(140, 200), 1),
            "bp_systolic": random.randint(90, 180),
            "bp_diastolic": random.randint(60, 120),
            "cholesterol": round(random.uniform(100, 300), 1),
            "glucose": round(random.uniform(70, 200), 1),
            "symptoms": random.choice(["Headache", "Chest Pain", "Dizziness", "Fatigue", "Cough", "None"])
        })
    return patients

if __name__ == "__main__":
    # Generate and save to JSON
    patients = generate_fake_data(10000)
    with open("fake_patients.json", "w") as f:
        json.dump(patients, f, indent=4)

    # Load into MongoDB
    clear_patients()
    insert_many_patients(patients)
    print(f"Inserted {len(patients)} patients into MongoDB.")
