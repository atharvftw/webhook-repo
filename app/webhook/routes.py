from flask import Blueprint, json, request, jsonify
from app.extensions import mongo
from datetime import datetime

webhook_bp = Blueprint('Webhook', __name__, url_prefix='/webhook')

@webhook_bp.route('/receiver', methods=["POST"])
def receiver():
    event_type = request.headers.get("X-GitHub-Event")
    data = request.json
    
    if not data:
        return jsonify({"error": "No data provided"}), 400

    parsed_event = {}

    try:
        if event_type == "push":
            parsed_event = {
                "request_id": data["head_commit"]["id"],
                "author": data["pusher"]["name"],
                "action": "PUSH",
                "from_branch": data["ref"].replace("refs/heads/", ""),
                "to_branch": data["ref"].replace("refs/heads/", ""), # For push, usually same branch
                "timestamp": data["head_commit"]["timestamp"]
            }
        
        elif event_type == "pull_request":
            action = "PULL_REQUEST"
            if data["action"] == "closed" and data["pull_request"]["merged"]:
                action = "MERGE"
            
            parsed_event = {
                "request_id": str(data["pull_request"]["id"]),
                "author": data["pull_request"]["user"]["login"],
                "action": action,
                "from_branch": data["pull_request"]["head"]["ref"],
                "to_branch": data["pull_request"]["base"]["ref"],
                "timestamp": data["pull_request"]["updated_at"]
            }
        
        else:
             # Ignore other events for now or return 200 to acknowledge
             return jsonify({"message": f"Event {event_type} ignored"}), 200

        # Insert into database
        inserted_id = insert_event(parsed_event)
        return jsonify({"message": "Event received", "id": inserted_id}), 201

    except KeyError as e:
        return jsonify({"error": f"Missing field in payload: {str(e)}"}), 400
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        return jsonify({"error": "Internal Server Error"}), 500

@webhook_bp.route('/events', methods=["GET"])
def get_events():
    parsed_events = []
    try:
         # Fetch latest 10 events, desc by timestamp (assuming natural order or add sort)
         # Using natural order (insertion order) + reverse for now as timestamp is string
         cursor = mongo.db.events.find().sort("_id", -1).limit(10)
         
         for event in cursor:
             # Convert ObjectId to string
             event["_id"] = str(event["_id"])
             parsed_events.append(event)
             
         return jsonify(parsed_events), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

def insert_event(data):
    """
    Validates and inserts a webhook event into the MongoDB collection.
    
    Expected Schema:
    {
        "request_id": str,
        "author": str,
        "action": str (PUSH, PULL_REQUEST, MERGE),
        "from_branch": str,
        "to_branch": str,
        "timestamp": str (UTC datetime)
    }
    """
    required_fields = ["request_id", "author", "action", "from_branch", "to_branch", "timestamp"]
    valid_actions = ["PUSH", "PULL_REQUEST", "MERGE"]

    # Basic Validation
    for field in required_fields:
        if field not in data:
            raise ValueError(f"Missing required field: {field}")
    
    if data["action"] not in valid_actions:
         raise ValueError(f"Invalid action: {data['action']}. Must be one of {valid_actions}")

    # Insert into database
    # Access the collection via the mongo extension
    events_collection = mongo.db.events
    result = events_collection.insert_one(data)
    return str(result.inserted_id)
