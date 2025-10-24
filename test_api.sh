#!/bin/bash

# Quick API Test Script
# Tests all endpoints to ensure they're working

echo "🧪 Contract Intelligence API - Quick Test"
echo "========================================"
echo ""

BASE_URL="http://localhost:8000"

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Test health endpoint
echo "1. Testing /healthz..."
response=$(curl -s -o /dev/null -w "%{http_code}" $BASE_URL/healthz)
if [ $response -eq 200 ]; then
    echo -e "${GREEN}✓${NC} Health check passed"
else
    echo -e "${RED}✗${NC} Health check failed (HTTP $response)"
fi
echo ""

# Test metrics endpoint
echo "2. Testing /metrics..."
response=$(curl -s -o /dev/null -w "%{http_code}" $BASE_URL/metrics/)
if [ $response -eq 200 ]; then
    echo -e "${GREEN}✓${NC} Metrics endpoint passed"
else
    echo -e "${RED}✗${NC} Metrics endpoint failed (HTTP $response)"
fi
echo ""

# Test docs endpoint
echo "3. Testing /docs..."
response=$(curl -s -o /dev/null -w "%{http_code}" $BASE_URL/docs)
if [ $response -eq 200 ]; then
    echo -e "${GREEN}✓${NC} Swagger docs accessible"
else
    echo -e "${RED}✗${NC} Swagger docs failed (HTTP $response)"
fi
echo ""

echo "========================================"
echo "Basic API tests complete!"
echo ""
echo "Next steps:"
echo "  1. Upload a PDF via /ingest/"
echo "  2. Extract fields via /extract/"
echo "  3. Ask questions via /ask/"
echo "  4. Run audit via /audit/"
echo ""
echo "Visit $BASE_URL/docs for interactive testing"