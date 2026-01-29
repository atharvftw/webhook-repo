import requests
from datetime import datetime, timezone

# Configuration
BASE_URL = "http://127.0.0.1:5000"
WEBHOOK_URL = f"{BASE_URL}/webhook/receiver"
EVENTS_URL = f"{BASE_URL}/webhook/events"

def simulate_push():
    print(f"[{datetime.now()}] Simulating PUSH event to Atlas...")
    payload = {
        "ref": "refs/heads/feature/atlas-test",
        "head_commit": {
            "id": "atlas_commit_123",
            "timestamp": datetime.now(timezone.utc).isoformat()
        },
        "pusher": {
            "name": "atlas_user"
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
        
        if latest_event and latest_event.get("request_id") == "atlas_commit_123":
            print("✅ UI/API has updated with the new event from Atlas!")
            print(f"   Event: {latest_event['author']} pushed to {latest_event['to_branch']}")
            return True
        else:
            print("⏳ Event not yet at top of list...")
            return False
            
    except Exception as e:
        print(f"❌ Failed to fetch events: {e}")
        return False

if __name__ == "__main__":
    if simulate_push():
        print("Waiting for Atlas write/read...")
        # Simple check
        if check_ui_update():
            print("\n🎉 Atlas Connection Verified!")
        else:
            print("\n❌ Atlas Verification Failed.")
