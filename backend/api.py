# backend/api.py
from flask import Flask, jsonify, request
from flask_cors import CORS

from db import get_all_patients, insert_patient_record, find_patient_by_id
from models import predict_risk

app = Flask(__name__)
CORS(app)

# ✅ Get all patients
@app.route("/patients", methods=["GET"])
def get_patients():
    patients = get_all_patients()
    return jsonify(patients), 200

# ✅ Insert a new patient
@app.route("/patients", methods=["POST"])

def add_patient():
    data = request.get_json()
    if not data:
        return jsonify({"error": "No data provided"}), 400

    # Predict risk using model
    try:
        risk_result = predict_risk(data)
    except Exception as e:
        print(f"Prediction error: {str(e)}")  # Debug print
        import traceback
        traceback.print_exc()  # Print full stack trace
        return jsonify({"error": f"Prediction failed: {str(e)}"}), 500

    # Add prediction to patient record
    data["risk_score"] = risk_result.get("risk_score")
    data["risk_label"] = risk_result.get("risk_label")

    inserted_id = insert_patient_record(data)
    return jsonify({"message": "Patient added", "id": inserted_id, "risk": risk_result}), 201

# ✅ Get a patient by ID
@app.route("/patients/<pid>", methods=["GET"])
def get_patient(pid):
    try:
        patient = find_patient_by_id(pid)
    except Exception:
        return jsonify({"error": "Invalid patient ID format"}), 400

    if not patient:
        return jsonify({"error": "Patient not found"}), 404

    # Convert ObjectId to string before returning
    patient["id"] = str(patient.pop("_id"))
    return jsonify(patient), 200


if __name__ == "__main__":
    app.run(port=5000, debug=True)
