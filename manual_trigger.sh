#!/bin/bash

BASE_URL="http://127.0.0.1:5001/webhook/receiver"

echo "1. Simulating PUSH event..."
curl -X POST "$BASE_URL" \
     -H "Content-Type: application/json" \
     -H "X-GitHub-Event: push" \
     -d '{
  "ref": "refs/heads/main",
  "head_commit": {
    "id": "manual_push_123",
    "timestamp": "'$(date -u +"%Y-%m-%dT%H:%M:%SZ")'"
  },
  "pusher": {
    "name": "manual_user"
  }
}'
echo -e "\n\n"

echo "2. Simulating PULL REQUEST (Open) event..."
curl -X POST "$BASE_URL" \
     -H "Content-Type: application/json" \
     -H "X-GitHub-Event: pull_request" \
     -d '{
  "action": "opened",
  "pull_request": {
    "id": 456,
    "user": {
      "login": "manual_user"
    },
    "head": {
      "ref": "feature-branch"
    },
    "base": {
      "ref": "main"
    },
    "updated_at": "'$(date -u +"%Y-%m-%dT%H:%M:%SZ")'",
    "merged": false
  }
}'
echo -e "\n\n"

echo "3. Simulating MERGE event..."
curl -X POST "$BASE_URL" \
     -H "Content-Type: application/json" \
     -H "X-GitHub-Event: pull_request" \
     -d '{
  "action": "closed",
  "pull_request": {
    "id": 789,
    "user": {
      "login": "manual_user"
    },
    "head": {
      "ref": "feature-branch"
    },
    "base": {
      "ref": "main"
    },
    "updated_at": "'$(date -u +"%Y-%m-%dT%H:%M:%SZ")'",
    "merged": true
  }
}'
echo -e "\n\n"

echo "Done! Check http://127.0.0.1:5001 to see the events."
