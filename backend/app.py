from flask import Flask, request, jsonify
from flask_pymongo import PyMongo
from werkzeug.security import generate_password_hash, check_password_hash
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
from bson import ObjectId
from google import genai
from flask_cors import CORS
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

app = Flask(__name__)
CORS(app)

# -------------------------
# MongoDB Atlas Connection
# -------------------------
app.config["MONGO_URI"] = os.getenv("MONGO_URI")
mongo = PyMongo(app)
users_collection = mongo.db.users

# -------------------------
# JWT Setup
# -------------------------
app.config["JWT_SECRET_KEY"] = os.getenv("JWT_SECRET_KEY", "supersecretkey")
jwt = JWTManager(app)

# -------------------------
# Gemini Setup
# -------------------------
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# -------------------------
# Routes
# -------------------------

@app.route('/')
def home():
    return jsonify({"message": "Flask + MongoDB + Gemini backend running!"}), 200


# -------------------------
# Register User
# -------------------------
@app.route('/register', methods=['POST'])
def register_user():
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")

    if not username or not password:
        return jsonify({"error": "Missing username or password"}), 400

    if users_collection.find_one({"username": username}):
        return jsonify({"error": "Username already exists"}), 400

    hashed_password = generate_password_hash(password)
    user_id = users_collection.insert_one({
        "username": username,
        "password": hashed_password
    }).inserted_id

    return jsonify({
        "message": "User registered successfully",
        "user_id": str(user_id)
    }), 201


# -------------------------
# Login User (Generates JWT)
# -------------------------
@app.route('/login', methods=['POST'])
def login_user():
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")

    user = users_collection.find_one({"username": username})
    if not user or not check_password_hash(user["password"], password):
        return jsonify({"error": "Invalid credentials"}), 401

    # Generate JWT Token
    access_token = create_access_token(identity=str(user["_id"]))

    return jsonify({
        "message": "Login successful",
        "access_token": access_token
    }), 200


# -------------------------
# Generate Study Plan (JWT Protected)
# -------------------------
@app.route('/studyplan', methods=['POST'])
@jwt_required()
def generate_study_plan():
    current_user = get_jwt_identity()
    data = request.get_json()
    topic = data.get("topic")

    if not topic:
        return jsonify({"error": "Topic is required"}), 400

    # Prompt explicitly asks Gemini to return valid JSON
    prompt = f"""
    You are an educational content planner. 
    Generate a 3-day study plan for the topic "{topic}".
    The response must be in a valid JSON structure with the following format:
    {{
      "duration": "3 Days",
      "overview": "Brief summary of the study plan",
      "days": [
        {{
          "day": 1,
          "title": "Day 1 Title",
          "goals": ["Goal 1", "Goal 2"],
          "topics": ["Topic 1", "Topic 2"],
          "practice": ["Activity 1", "Activity 2"]
        }},
        {{
          "day": 2,
          "title": "Day 2 Title",
          "goals": [...],
          "topics": [...],
          "practice": [...]
        }},
        {{
          "day": 3,
          "title": "Day 3 Title",
          "goals": [...],
          "topics": [...],
          "practice": [...]
        }}
      ],
      "resources": [
        {{
          "type": "Book or Course",
          "title": "Resource Title",
          "author or platform": "Name"
        }}
      ]
    }}
    Return ONLY valid JSON, nothing else.
    """

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )

        # Try to parse Gemini response into JSON
        import json
        plan_text = response.text.strip()

        # Ensure response is valid JSON (Gemini sometimes adds explanations)
        try:
            plan_json = json.loads(plan_text)
        except json.JSONDecodeError:
            # Attempt to extract JSON if Gemini adds extra text
            import re
            json_str = re.search(r'\{[\s\S]*\}', plan_text)
            if json_str:
                plan_json = json.loads(json_str.group())
            else:
                plan_json = {"raw_output": plan_text}

        return jsonify({
            "user_id": current_user,
            "topic": topic,
            "study_plan": plan_json
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500



# -------------------------
# Protected Route Example
# -------------------------
@app.route('/profile', methods=['GET'])
@jwt_required()
def profile():
    user_id = get_jwt_identity()
    user = users_collection.find_one({"_id": ObjectId(user_id)}, {"password": 0})
    if not user:
        return jsonify({"error": "User not found"}), 404
    user["_id"] = str(user["_id"])
    return jsonify(user), 200


# -------------------------
# Run App
# -------------------------
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
