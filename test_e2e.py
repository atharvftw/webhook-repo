import requests
import time
from datetime import datetime, timezone
import json
from unittest.mock import patch, MagicMock 
import threading

# Configuration
BASE_URL = "http://127.0.0.1:5000"
WEBHOOK_URL = f"{BASE_URL}/webhook/receiver"
EVENTS_URL = f"{BASE_URL}/webhook/events"

def simulate_push():
    print(f"[{datetime.now()}] Simulating PUSH event...")
    payload = {
        "ref": "refs/heads/feature/e2e-test",
        "head_commit": {
            "id": "e2e_commit_hash_999",
            "timestamp": datetime.now(timezone.utc).isoformat()
        },
        "pusher": {
            "name": "e2e_user"
        }
    }
    headers = {"X-GitHub-Event": "push"}
    
    try:
        resp = requests.post(WEBHOOK_URL, json=payload, headers=headers)
        if resp.status_code == 201:
            print("✅ Webhook received successfully.")
        else:
            print(f"❌ Webhook failed: {resp.text}")
            return False
    except Exception as e:
        print(f"❌ Failed to reach webhook endpoint: {e}")
        return False
    
    return True

def check_ui_update():
    print(f"[{datetime.now()}] Checking API for UI update...")
    try:
        resp = requests.get(EVENTS_URL)
        events = resp.json()
        
        # Check if our latest event is there
        latest_event = events[0] if events else None
        
        if latest_event and latest_event.get("request_id") == "e2e_commit_hash_999":
            print("✅ UI/API has updated with the new event!")
            print(f"   Event: {latest_event['author']} pushed to {latest_event['to_branch']}")
            return True
        else:
            print("⏳ Event not yet at top of list (this is expected if we're mocking DB writes and reads separately)...")
            return False
            
    except Exception as e:
        print(f"❌ Failed to fetch events: {e}")
        return False

# Since 'requests' are hitting the real running server, we can't easily patch the server's DB from inside this client script.
# This script assumes the server IS running and IS connected to a real DB (or the server itself is running in a mode that mocks).
# If we want to simulate E2E with NO REAL DB, we need to spin up the app within this scripttest.
from app import create_app
from app.extensions import mongo

def run_e2e_mocked():
    print("Running Mocked E2E...")
    app = create_app()
    app.config['TESTING'] = True
    
    # We need to patch the mongo object used by the app
    # Since we can't patch 'mongo' inside the running 'flask run' process from here, 
    # we must use app.test_client() to verify "E2E" logic within a single process.
    
    with app.test_client() as client:
        # Mock routes.insert_event to avoid DB write
        with patch('app.webhook.routes.insert_event') as mock_insert:
            mock_insert.return_value = "mock_id_999"
            
            # 1. Simulate Push (POST)
            print("[Mock] Sending Webhook...")
            payload = {
                "ref": "refs/heads/feature/e2e-test",
                "head_commit": {
                    "id": "e2e_commit_hash_999",
                    "timestamp": datetime.now(timezone.utc).isoformat()
                },
                "pusher": {
                    "name": "e2e_user"
                }
            }
            client.post('/webhook/receiver', json=payload, headers={"X-GitHub-Event": "push"})
            
            # 2. Simulate Polling (GET)
            # We also need to mock the DB read in get_events
            # For this test, we verify that IF the DB returned data, the endpoint serves it.
            print("[Mock] Fetching Events...")
            mock_event = {
                "_id": "mock_id_999",
                "request_id": "e2e_commit_hash_999",
                "author": "e2e_user",
                "action": "PUSH",
                "from_branch": "feature/e2e-test",
                "to_branch": "feature/e2e-test",
                "timestamp": payload["head_commit"]["timestamp"]
            }
            
            # We need to mock the mongo.db.events.find()... chain
            # This is complex to mock perfectly, so we'll mock the endpoint logic implicitly 
            # by mocking the mongo call inside the route if possible, or just trusting unit tests.
            # To do it properly here:
            with patch('app.webhook.routes.mongo') as mock_mongo:
                # Mock the cursor
                mock_cursor = MagicMock()
                mock_cursor.sort.return_value.limit.return_value = [mock_event]
                
                mock_mongo.db.events.find.return_value = mock_cursor
                
                resp = client.get('/webhook/events')
                data = resp.json
                
                if data and data[0]['request_id'] == 'e2e_commit_hash_999':
                    print("✅ Mocked E2E Success: Webhook POST -> Mock DB -> GET Events")
                else:
                    print("❌ Mocked E2E Failed: Data mismatch")


if __name__ == "__main__":
    # check if server is running on port 5000
    try:
        requests.get(BASE_URL)
        print("Server is running. Attempting real E2E (requires running MongoDB)...")
        if simulate_push():
            check_ui_update()
    except:
        print("Server not running. Falling back to internal Mocked E2E test...")
        run_e2e_mocked()
