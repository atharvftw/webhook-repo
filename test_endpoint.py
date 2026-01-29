from app import create_app
import json
from unittest.mock import patch

app = create_app()

def test_webhook_endpoints():
    with app.test_client() as client:
        # Mocking the insert_event function in the routes module to avoid DB dependency
        with patch('app.webhook.routes.insert_event') as mock_insert:
            mock_insert.return_value = "mock_id_123"

            # 1. Test Push Event
            push_payload = {
                "ref": "refs/heads/feature/nested/branch",
                "head_commit": {
                    "id": "commit_hash_123",
                    "timestamp": "2023-01-01T12:00:00Z"
                },
                "pusher": {
                    "name": "test_user"
                }
            }
            headers = {"X-GitHub-Event": "push"}
            
            try:
                response = client.post('/webhook/receiver', 
                                     data=json.dumps(push_payload),
                                     headers=headers,
                                     content_type='application/json')
                
                print(f"Push Event Test: Status {response.status_code}")
                # print(f"Response: {response.json}")
                
                if response.status_code == 201:
                    print("✅ Push event success")
                    # Verify call args
                    args = mock_insert.call_args[0][0]
                    expected_branch = "feature/nested/branch"
                    if args['action'] == 'PUSH' and args['request_id'] == 'commit_hash_123' and args['from_branch'] == expected_branch:
                        print("   -> Parsing Verified (Nested Branch)")
                    else:
                        print(f"   -> Parsed Incorrectly: {args}")
                else:
                     print(f"❌ Push event failed: {response.json}")
            except Exception as e:
                 print(f"❌ Push event exception: {e}")


            # 2. Test Pull Request Event (Open)
            pr_payload = {
                "action": "opened",
                "pull_request": {
                    "id": 101,
                    "user": {"login": "pr_author"},
                    "head": {"ref": "feature-branch"},
                    "base": {"ref": "main"},
                    "updated_at": "2023-01-02T12:00:00Z",
                    "merged": False
                }
            }
            headers = {"X-GitHub-Event": "pull_request"}
            
            try:
                response = client.post('/webhook/receiver', 
                                     data=json.dumps(pr_payload),
                                     headers=headers,
                                     content_type='application/json')
                
                print(f"PR Event Test: Status {response.status_code}")
                
                if response.status_code == 201:
                    print("✅ PR event success")
                    args = mock_insert.call_args[0][0]
                    if args['action'] == 'PULL_REQUEST' and args['request_id'] == '101':
                         print("   -> Parsing Verified")
                    else:
                        print(f"   -> Parsed Incorrectly: {args}")
                else:
                     print(f"❌ PR event failed: {response.json}")

            except Exception as e:
                 print(f"❌ PR event exception: {e}")

            # 3. Test Merge Event
            merge_payload = {
                "action": "closed",
                "pull_request": {
                    "id": 102,
                    "user": {"login": "pr_author"},
                    "head": {"ref": "feature-branch"},
                    "base": {"ref": "main"},
                    "updated_at": "2023-01-03T12:00:00Z",
                    "merged": True
                }
            }
            headers = {"X-GitHub-Event": "pull_request"}
            
            try:
                response = client.post('/webhook/receiver', 
                                     data=json.dumps(merge_payload),
                                     headers=headers,
                                     content_type='application/json')
                
                print(f"Merge Event Test: Status {response.status_code}")
                
                if response.status_code == 201:
                    print("✅ Merge event success")
                    args = mock_insert.call_args[0][0]
                    if args['action'] == 'MERGE':
                        print("   -> Parsing Verified")
                    else:
                         print(f"   -> Parsed Incorrectly: {args}")
                else:
                     print(f"❌ Merge event failed: {response.json}")
            
            except Exception as e:
                 print(f"❌ Merge event exception: {e}")

if __name__ == "__main__":
    test_webhook_endpoints()
