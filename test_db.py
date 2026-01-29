from app import create_app
from app.extensions import mongo
from datetime import datetime, timezone

# Since we are using an app factory pattern, we need to create an app context for testing
app = create_app()

def test_mongo_connection():
    with app.app_context():
        try:
            # Check if we can connect to the server
            mongo.cx.admin.command('ping')
            print("MongoDB connection successful!")
        except Exception as e:
            print(f"MongoDB connection failed: {e}")
            return

def test_insert_event():
    # Import the insert helper - note: logic is now inside routes, 
    # but strictly we should probably separate service logic from routes.
    # For now, we'll verify via the route logic if possible or just import the function if accessible.
    # To keep it simple and testable, importing from routes (though slightly circular if not careful)
    from app.webhook.routes import insert_event
    
    with app.app_context():
        # Valid Data
        valid_data = {
            "request_id": "test_req_123",
            "author": "test_user",
            "action": "PUSH",
            "from_branch": "feature",
            "to_branch": "main",
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
        
        try:
            inserted_id = insert_event(valid_data)
            print(f"Successfully inserted event with ID: {inserted_id}")
        except Exception as e:
            print(f"Failed to insert valid event: {e}")

        # Invalid Data (Missing field)
        invalid_data = {
            "request_id": "test_req_invalid",
            "author": "test_user"
            # Missing other fields
        }
        
        try:
            insert_event(invalid_data)
            print("Error: Invalid event was inserted!")
        except ValueError as e:
            print(f"Correctly caught invalid event: {e}")
        except Exception as e:
            print(f"Caught unexpected error for invalid event: {e}")

if __name__ == "__main__":
    print("Testing MongoDB Setup...")
    test_mongo_connection()
    test_insert_event()
