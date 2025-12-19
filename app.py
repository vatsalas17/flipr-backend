print("Starting Flask app...")

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from pymongo import MongoClient
from dotenv import load_dotenv
from bson import ObjectId
import os

# ================= LOAD ENV =================
load_dotenv()

# ================= APP CONFIG =================
UPLOAD_FOLDER = "uploads"

app = Flask(__name__)
CORS(app)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# ================= DATABASE =================
client = MongoClient(os.getenv("MONGO_URI"))
db = client["flipr_db"]

# ================= HOME =================
@app.route("/")
def home():
    return "Backend running"

# ================= SERVE IMAGES =================
@app.route("/uploads/<filename>")
def uploaded_file(filename):
    return send_from_directory(app.config["UPLOAD_FOLDER"], filename)

# ================= PROJECTS =================
@app.route("/api/projects", methods=["GET"])
def get_projects():
    projects = []
    for p in db.projects.find():
        p["_id"] = str(p["_id"])
        projects.append(p)
    return jsonify(projects)

@app.route("/api/projects", methods=["POST"])
def add_project():
    name = request.form["name"]
    description = request.form["description"]
    image = request.files["image"]

    image_path = os.path.join(UPLOAD_FOLDER, image.filename)
    image.save(image_path)

    db.projects.insert_one({
        "name": name,
        "description": description,
        "image": f"uploads/{image.filename}"
    })

    return jsonify({"message": "Project added"})

@app.route("/api/projects/<id>", methods=["DELETE"])
def delete_project(id):
    db.projects.delete_one({"_id": ObjectId(id)})
    return jsonify({"message": "Project deleted"})

# ================= CLIENTS =================
@app.route("/api/clients", methods=["GET"])
def get_clients():
    clients = []
    for c in db.clients.find():
        c["_id"] = str(c["_id"])
        clients.append(c)
    return jsonify(clients)

@app.route("/api/clients", methods=["POST"])
def add_client():
    name = request.form["name"]
    designation = request.form["designation"]
    description = request.form["description"]
    image = request.files["image"]

    image_path = os.path.join(UPLOAD_FOLDER, image.filename)
    image.save(image_path)

    db.clients.insert_one({
        "name": name,
        "designation": designation,
        "description": description,
        "image": f"uploads/{image.filename}"
    })

    return jsonify({"message": "Client added"})

@app.route("/api/clients/<id>", methods=["DELETE"])
def delete_client(id):
    db.clients.delete_one({"_id": ObjectId(id)})
    return jsonify({"message": "Client deleted"})

# ================= CONTACT =================
@app.route("/api/contact", methods=["POST"])
def add_contact():
    data = request.json
    db.contacts.insert_one(data)
    return jsonify({"message": "Contact saved"})

@app.route("/api/contact", methods=["GET"])
def get_contacts():
    contacts = list(db.contacts.find({}, {"_id": 0}))
    return jsonify(contacts)

# ================= NEWSLETTER =================
@app.route("/api/subscribe", methods=["POST"])
def subscribe():
    data = request.json
    db.subscribers.insert_one(data)
    return jsonify({"message": "Subscribed"})

@app.route("/api/subscribe", methods=["GET"])
def get_subscribers():
    subscribers = list(db.subscribers.find({}, {"_id": 0}))
    return jsonify(subscribers)

# ================= RUN =================
if __name__ == "__main__":
    app.run(debug=True)
