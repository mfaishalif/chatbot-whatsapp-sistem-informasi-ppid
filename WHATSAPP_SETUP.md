# WhatsApp Business API Setup Guide

## Prerequisites

1. **Facebook Business Account** - Create at [business.facebook.com](https://business.facebook.com)
2. **Meta for Developers Account** - Sign up at [developers.facebook.com](https://developers.facebook.com)

## Step-by-Step Setup

### 1. Create WhatsApp Business App

1. Go to [Meta for Developers](https://developers.facebook.com/apps/)
2. Click **"Create App"**
3. Select **"Business"** as app type
4. Enter app details:
   - **App Name**: PPID Bojonegoro Chatbot
   - **App Contact Email**: your-email@example.com
5. Click **"Create App"**

### 2. Add WhatsApp Product

1. In your app dashboard, find **"WhatsApp"** under **"Add products to your app"**
2. Click **"Set Up"**
3. Select your **Business Portfolio** or create a new one

### 3. Get Test Phone Number (For Development)

1. Go to **WhatsApp > Getting Started**
2. You'll see a **Test Phone Number** (e.g., +1 555 025 3483)
3. Send a test message to this number from your personal WhatsApp
4. Add your personal WhatsApp number as a recipient

### 4. Get API Credentials

#### A. Phone Number ID
1. Go to **WhatsApp > API Setup**
2. Copy the **Phone number ID** (e.g., `123456789012345`)
3. Add to `.env`: `WHATSAPP_PHONE_NUMBER_ID=123456789012345`

#### B. Access Token
**Option 1: Temporary Token (24 hours, for testing)**
1. In **WhatsApp > API Setup**, copy the **Temporary access token**
2. Add to `.env`: `WHATSAPP_ACCESS_TOKEN=<token>`

**Option 2: Permanent Token (recommended for production)**
1. Go to **WhatsApp > Configuration**
2. Click **"Create System User"** in Business Settings
3. Generate a permanent token with `whatsapp_business_messaging` permission
4. Save this token securely

#### C. Verify Token
1. Create a random string (e.g., `my_secret_verify_token_12345`)
2. Add to `.env`: `WHATSAPP_VERIFY_TOKEN=my_secret_verify_token_12345`

### 5. Configure Webhook

#### A. Setup Public URL

**For Local Development (using ngrok):**
```bash
# Install ngrok
npm install -g ngrok

# Start ngrok tunnel
ngrok http 8000

# You'll get a URL like: https://abc123.ngrok-free.app
```

**For Production:**
- Use your actual domain (e.g., `https://ppid.bojonegorokab.go.id`)
- Ensure SSL certificate is valid

#### B. Register Webhook in Meta

1. Go to **WhatsApp > Configuration**
2. Under **Webhook**, click **"Edit"**
3. Enter:
   - **Callback URL**: `https://your-domain.com/api/whatsapp/webhook`
   - **Verify Token**: Same as your `WHATSAPP_VERIFY_TOKEN`
4. Click **"Verify and Save"**
5. Subscribe to **"messages"** webhook field

### 6. Test the Integration

```bash
# 1. Add credentials to .env
cp backend/.env.whatsapp.example backend/.env.whatsapp
# Edit backend/.env.whatsapp with your credentials

# 2. Load environment variables
source backend/.env.whatsapp

# 3. Restart backend
# The server will pick up the new variables

# 4. Send test message from WhatsApp
# Send "Halo" to your WhatsApp Business number
# You should receive a greeting response
```

### 7. Verify Status

Check integration status:
```bash
curl http://localhost:8000/api/whatsapp/status
```

Expected response:
```json
{
  "configured": true,
  "phone_number_id": "123456789012345",
  "active_sessions": 0,
  "api_version": "v21.0"
}
```

## Using with Production Phone Number

To use your actual business WhatsApp number:

1. **Verify Business** in Meta Business Suite
2. **Add Phone Number**:
   - Go to **WhatsApp > Getting Started**
   - Click **"Add phone number"**
   - Verify your business phone via SMS/call
3. **Update Configuration**:
   - Get the new **Phone Number ID**
   - Update `.env` with the production credentials

## Sending Test Messages

```python
# Using the test endpoint
import requests

requests.post("http://localhost:8000/api/whatsapp/send-test", params={
    "phone_number": "62812345678",  # Recipient number with country code
    "message": "Hello from PPID Chatbot!"
})
```

## Common Issues

### 1. Webhook Verification Fails
- **Check**: Verify token matches exactly
- **Check**: URL is publicly accessible
- **Check**: Backend server is running

### 2. Messages Not Received
- **Check**: Webhook is subscribed to "messages" field
- **Check**: Access token is valid (regenerate if expired)
- **Check**: Logs in backend for errors

### 3. Cannot Send Messages
- **Check**: Phone Number ID is correct
- **Check**: Access token has `whatsapp_business_messaging` permission
- **Check**: Recipient number is in correct format (+country code)

## Rate Limits

- **Test Number**: 1,000 messages/day
- **Production**: Up to 10,000 messages/day (varies by tier)
- **Media Files**: 30-day expiration on WhatsApp servers

## Next Steps

1. Test with personal WhatsApp number
2. Complete full registration flow via WhatsApp
3. Upload test KTP image
4. Verify data saved to database
5. Graduate to production phone number when ready
