# Integration Guide: Webhooks, SDKs, and Third-Party Connections

## Overview

This guide covers how to integrate Example Platform with external systems using our REST API, webhooks, official SDKs, and native integration connectors.

---

## REST API Integration

### Base URLs

| Environment | Base URL |
|-------------|----------|
| Production | `https://api.example.com/v1` |
| Sandbox | `https://sandbox-api.example.com/v1` |

Always use the sandbox environment for development and testing to avoid affecting production data.

### Authentication

All API requests require a Bearer token in the `Authorization` header:

```http
GET /v1/records HTTP/1.1
Host: api.example.com
Authorization: Bearer YOUR_API_KEY
Content-Type: application/json
Accept: application/json
```

### Making Your First Request

Test connectivity with the ping endpoint:
```bash
curl -X GET https://api.example.com/v1/ping \
  -H "Authorization: Bearer YOUR_API_KEY"
```

Expected response:
```json
{
  "status": "ok",
  "authenticated": true,
  "account_id": "acc_abc123",
  "plan": "pro"
}
```

### Request and Response Format

- All request bodies must be valid JSON with `Content-Type: application/json`
- All responses are JSON
- Timestamps use ISO 8601 format: `2024-01-15T10:30:00Z`
- IDs use a prefixed format: `rec_`, `usr_`, `org_`, `wbh_`

### Pagination

List endpoints support cursor-based pagination:
```http
GET /v1/records?limit=50&cursor=rec_abc123
```

Response includes:
```json
{
  "data": [...],
  "next_cursor": "rec_xyz789",
  "has_more": true,
  "total_count": 245
}
```

---

## Webhooks

Webhooks allow Example Platform to push real-time event notifications to your server when specific actions occur.

### Supported Events

| Event | Description |
|-------|-------------|
| `record.created` | A new record was created |
| `record.updated` | An existing record was modified |
| `record.deleted` | A record was deleted |
| `pipeline.completed` | A data pipeline finished execution |
| `pipeline.failed` | A pipeline encountered an error |
| `user.invited` | A new user was invited to the org |
| `billing.payment_failed` | A payment charge failed |
| `billing.subscription_changed` | Plan was upgraded or downgraded |

### Setting Up a Webhook

1. Go to **Settings > Integrations > Webhooks**
2. Click **Add Webhook**
3. Enter your endpoint URL (must be HTTPS)
4. Select the events to subscribe to
5. Click **Save**

Our system will send a test event to verify your endpoint is reachable.

### Webhook Payload Format

```json
{
  "id": "evt_abc123",
  "type": "record.created",
  "created_at": "2024-01-15T10:30:00Z",
  "data": {
    "object": "record",
    "id": "rec_xyz789",
    "name": "Sample Record",
    "created_by": "usr_def456"
  }
}
```

### Verifying Webhook Signatures

Every webhook includes an `X-Example-Signature` header. Verify it to ensure the payload is authentic:

```python
import hmac
import hashlib

def verify_webhook_signature(payload_body: bytes, signature: str, secret: str) -> bool:
    expected = hmac.new(
        secret.encode('utf-8'),
        payload_body,
        hashlib.sha256
    ).hexdigest()
    return hmac.compare_digest(f"sha256={expected}", signature)
```

### Webhook Retry Policy

If your endpoint returns a non-2xx response, we retry with exponential backoff:
- Attempt 1: Immediate
- Attempt 2: 5 minutes later
- Attempt 3: 30 minutes later
- Attempt 4: 2 hours later
- Attempt 5: 5 hours later

After 5 failed attempts, the webhook is marked as failed and you will receive an email alert. You can manually retry from **Settings > Integrations > Webhooks > Event Log**.

---

## Official SDKs

### Python SDK

**Installation:**
```bash
pip install example-platform-sdk
```

**Basic Usage:**
```python
from example_sdk import Client

client = Client(api_key="YOUR_API_KEY")

# List records
records = client.records.list(limit=10)
for record in records.data:
    print(record.id, record.name)

# Create a record
new_record = client.records.create(
    name="My Record",
    type="data",
    metadata={"source": "import"}
)

# Update a record
client.records.update(record_id="rec_abc123", name="Updated Name")

# Delete a record
client.records.delete(record_id="rec_abc123")
```

### Node.js SDK

**Installation:**
```bash
npm install @example/platform-sdk
```

**Basic Usage:**
```javascript
const { Client } = require('@example/platform-sdk');

const client = new Client({ apiKey: 'YOUR_API_KEY' });

// Async/await example
async function main() {
  const records = await client.records.list({ limit: 10 });
  console.log(records.data);
  
  const newRecord = await client.records.create({
    name: 'My Record',
    type: 'data'
  });
  console.log('Created:', newRecord.id);
}
main();
```

---

## Native Integrations

### Database Connections

**PostgreSQL:**
1. Go to **Integrations > Databases > PostgreSQL**
2. Enter: Host, Port (default: 5432), Database name, Username, Password
3. Enable SSL if required by your database server
4. Click **Test Connection**, then **Save**

**Required PostgreSQL permissions:**
```sql
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO example_user;
GRANT USAGE ON SCHEMA public TO example_user;
```

### Slack Integration

1. Go to **Integrations > Notifications > Slack**
2. Click **Connect Slack**
3. Authorize the app in your Slack workspace
4. Select the default channel for notifications
5. Choose which events trigger Slack messages

### Zapier Integration

Our Zapier app supports 50+ triggers and actions, enabling no-code integrations with 5,000+ apps:
1. Visit: https://zapier.com/apps/example-platform/integrations
2. Connect your account using your API key
3. Build Zaps using our triggers (new record, pipeline completed, etc.) and actions

---

## Common Integration Issues

**Q: My webhook endpoint is not receiving events**
- Verify your endpoint returns HTTP 200 immediately (before processing)
- Check firewall rules allow inbound requests from our IP range: 203.0.113.0/24
- Review the webhook event log in Settings > Integrations > Webhooks

**Q: The SDK throws authentication errors**
- Verify `EXAMPLE_API_KEY` environment variable is set correctly
- Check the key has the required scopes for the operation
- Ensure you're using the correct environment (production vs sandbox)

**Q: Database connection fails with SSL error**
- Enable SSL in the connection settings
- Download our CA certificate from Settings > Integrations > Security and add it to your trusted certificates
