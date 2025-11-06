#!/bin/bash
# Simple API test script
# Start server with: uvicorn app.main:app --port 8000
# Then run: bash test_api.sh

BASE_URL="http://localhost:8000"

echo "====================================="
echo "Testing SafePay BFF API"
echo "====================================="

# Test health endpoint
echo -e "\n1. Testing /health endpoint..."
curl -s "$BASE_URL/health" | python3 -m json.tool

# Test quote endpoint (will need a valid user_id from database)
echo -e "\n2. Testing /api/v1/payments/quote endpoint..."
curl -s -X POST "$BASE_URL/api/v1/payments/quote" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "7fc8c020-1c30-4601-8529-dd37e2a77cd7",
    "beneficiary": {
      "name": "Suspicious Investment Ltd",
      "acct_ref": "SUS999"
    },
    "amount": 4500.00,
    "currency": "SGD",
    "memo": "urgent investment opportunity"
  }' | python3 -m json.tool

echo -e "\n====================================="
echo "Test completed"
echo "====================================="
