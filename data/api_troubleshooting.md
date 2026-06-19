# API Troubleshooting Guide

## Overview
This guide covers the most common API authentication and integration issues encountered when using our platform's REST API.

---

## Authentication Errors

### 401 Unauthorized

A `401 Unauthorized` error occurs when the API key or bearer token provided in the request header is invalid, expired, or missing.

**Common Causes:**
- The API key has been revoked or regenerated
- The `Authorization` header is malformed
- The token has expired (tokens expire after 24 hours by default)
- The wrong environment key is being used (e.g., sandbox key in production)

**Resolution Steps:**

1. Verify the `Authorization` header format:
   ```
   Authorization: Bearer <your_api_token>
   ```
2. Log into the developer portal at `dashboard.example.com/api-keys`
3. Navigate to **Settings > API Keys**
4. Check if the key is marked as **Active**
5. If revoked, click **Regenerate Key** and update your environment variables
6. Confirm you are using the correct environment (Production vs Sandbox)

**Code Example (Python):**
```python
import requests

headers = {
    "Authorization": "Bearer YOUR_API_KEY",
    "Content-Type": "application/json"
}

response = requests.get("https://api.example.com/v1/status", headers=headers)
print(response.status_code, response.json())
```

---

### 403 Forbidden

A `403 Forbidden` error means the key is valid but does not have permission to access the requested resource.

**Common Causes:**
- The API key lacks the required scopes
- The endpoint is restricted to Enterprise plans
- IP allowlisting is enabled and your IP is not whitelisted

**Resolution Steps:**
1. Check your key's permission scopes in **Settings > API Keys > Scopes**
2. Required scopes for common operations:
   - `read:data` — GET requests
   - `write:data` — POST/PUT/PATCH requests
   - `admin:settings` — Organization-level changes
3. If the endpoint requires Enterprise access, contact your account manager
4. If IP allowlisting is active, add your IP at **Settings > Security > IP Allowlist**

---

## Rate Limiting

### 429 Too Many Requests

Our API enforces rate limits to ensure platform stability.

**Rate Limit Tiers:**
| Plan | Requests/Minute | Requests/Day |
|------|----------------|-------------|
| Free | 60 | 1,000 |
| Pro | 300 | 10,000 |
| Enterprise | 1,000 | Unlimited |

**Response Headers:**
```
X-RateLimit-Limit: 300
X-RateLimit-Remaining: 0
X-RateLimit-Reset: 1698765432
Retry-After: 60
```

**Resolution Steps:**
1. Implement exponential backoff:
   ```python
   import time
   import random

   def api_call_with_backoff(func, max_retries=5):
       for attempt in range(max_retries):
           try:
               return func()
           except RateLimitError:
               sleep = (2 ** attempt) + random.uniform(0, 1)
               time.sleep(sleep)
   ```
2. Cache frequently requested data locally
3. Batch requests where the API supports bulk operations
4. Upgrade your plan if consistently hitting limits

---

## OAuth 2.0 Flow

For user-delegated access, use our OAuth 2.0 authorization code flow:

**Step 1: Redirect user to authorization URL**
```
GET https://auth.example.com/oauth/authorize
  ?client_id=YOUR_CLIENT_ID
  &redirect_uri=https://yourapp.com/callback
  &response_type=code
  &scope=read:data write:data
  &state=RANDOM_STATE_STRING
```

**Step 2: Exchange code for token**
```
POST https://auth.example.com/oauth/token
Content-Type: application/x-www-form-urlencoded

grant_type=authorization_code
&code=RETURNED_AUTH_CODE
&redirect_uri=https://yourapp.com/callback
&client_id=YOUR_CLIENT_ID
&client_secret=YOUR_CLIENT_SECRET
```

**Step 3: Use the access token**
```
Authorization: Bearer ACCESS_TOKEN
```

Tokens expire after 3600 seconds. Use the `refresh_token` to obtain a new access token without re-authorization.

---

## Webhook Signature Verification

Verify incoming webhooks to prevent spoofing:

```python
import hmac
import hashlib

def verify_webhook(payload_body, signature_header, secret):
    expected = hmac.new(
        secret.encode(),
        payload_body,
        hashlib.sha256
    ).hexdigest()
    return hmac.compare_digest(f"sha256={expected}", signature_header)
```

---

## Common Error Codes Reference

| Code | Meaning | Action |
|------|---------|--------|
| 400 | Bad Request — malformed JSON or missing fields | Validate request body |
| 401 | Unauthorized — invalid/expired token | Regenerate API key |
| 403 | Forbidden — insufficient permissions | Check key scopes |
| 404 | Not Found — resource does not exist | Verify endpoint URL |
| 409 | Conflict — duplicate resource | Check for existing records |
| 422 | Unprocessable Entity — validation failure | Review field constraints |
| 429 | Too Many Requests — rate limit exceeded | Implement backoff |
| 500 | Internal Server Error — platform issue | Contact support |
| 503 | Service Unavailable — maintenance | Check status page |

For persistent errors, include your **Request ID** (found in `X-Request-ID` response header) when contacting support.
