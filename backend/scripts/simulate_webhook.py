import requests
import json
import time
import sys
import os
import argparse

DEFAULT_PHONE_NUMBER = "6281234567894"

def send_message(text=None, image_path=None, doc_path=None, phone_number=DEFAULT_PHONE_NUMBER):
    url = "http://localhost:8001/api/whatsapp/webhook"
    
    timestamp = str(int(time.time()))
    message_id = f"wamid.HBgL{timestamp}"
    
    message_payload = {
        "from": phone_number,
        "id": message_id,
        "timestamp": timestamp,
    }
    
    if image_path:
        abs_path = os.path.abspath(image_path)
        message_payload["type"] = "image"
        message_payload["image"] = {
            "mime_type": "image/jpeg",
            "sha256": "fake_sha256",
            "id": f"SIMULATED_FILE:{abs_path}",
            "filename": os.path.basename(abs_path),
            "caption": text or ""
        }
        print(f"Sending Image: {abs_path}")
        
    elif doc_path:
        abs_path = os.path.abspath(doc_path)
        message_payload["type"] = "document"
        message_payload["document"] = {
            "mime_type": "application/pdf",
            "sha256": "fake_sha256",
            "id": f"SIMULATED_FILE:{abs_path}",
            "filename": os.path.basename(abs_path),
            "caption": text or ""
        }
        print(f"Sending Document: {abs_path}")
        
    else:
        message_payload["type"] = "text"
        message_payload["text"] = {
            "body": text or ""
        }
        print(f"Sending Text: '{text}'")

    payload = {
        "object": "whatsapp_business_account",
        "entry": [
            {
                "id": "123456789",
                "changes": [
                    {
                        "value": {
                            "messaging_product": "whatsapp",
                            "metadata": {
                                "display_phone_number": "1234567890",
                                "phone_number_id": "1234567890"
                            },
                            "contacts": [
                                {
                                    "profile": {
                                        "name": "Test User"
                                    },
                                    "wa_id": phone_number
                                }
                            ],
                            "messages": [message_payload]
                        },
                        "field": "messages"
                    }
                ]
            }
        ]
    }
    
    headers = {
        "Content-Type": "application/json"
    }
    
    try:
        response = requests.post(url, json=payload, headers=headers)
        print(f"Status: {response.status_code}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Simulate WhatsApp Webhook")
    parser.add_argument("text", nargs="?", help="Message text")
    parser.add_argument("--image", help="Path to image file")
    parser.add_argument("--document", help="Path to document file")
    parser.add_argument("--phone", default=DEFAULT_PHONE_NUMBER, help="Sender phone number")
    
    args = parser.parse_args()
    
    if not args.text and not args.image and not args.document:
        print("Error: Must provide text, --image, or --document")
        sys.exit(1)
        
    send_message(args.text, args.image, args.document, args.phone)
