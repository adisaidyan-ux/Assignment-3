# /// script
# dependencies = [
#   "google-api-python-client",
#   "google-auth-oauthlib",
#   "google-auth-httplib2",
#   "python-dateutil",
# ]
# ///

import os
import os.path
import base64
import json
from datetime import datetime, timedelta
from dateutil import parser as date_parser

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

# If modifying these scopes, delete the file token.json.
SCOPES = [
    'https://www.googleapis.com/auth/gmail.modify',
    'https://www.googleapis.com/auth/gmail.send',
    'https://www.googleapis.com/auth/calendar'
]

CREDENTIALS_DIR = 'assignment-3'
CREDENTIALS_FILE = os.path.join(CREDENTIALS_DIR, 'credentials.json')
TOKEN_FILE = os.path.join(CREDENTIALS_DIR, 'token.json')

def get_credentials():
    creds = None
    if os.path.exists(TOKEN_FILE):
        creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_FILE, SCOPES)
            creds = flow.run_local_server(port=0)
        with open(TOKEN_FILE, 'w') as token:
            token.write(creds.to_json())
    return creds

def get_gmail_service(creds):
    return build('gmail', 'v1', credentials=creds)

def get_calendar_service(creds):
    return build('calendar', 'v3', credentials=creds)

def find_label_id(service, label_name):
    try:
        results = service.users().labels().list(userId='me').execute()
        labels = results.get('labels', [])
        for label in labels:
            if label['name'] == label_name:
                return label['id']
    except Exception as e:
        print(f"Error finding label: {e}")
    return None

def extract_event_details(message):
    snippet = message.get('snippet', '')
    payload = message.get('payload', {})
    headers = payload.get('headers', [])
    
    print(f"DEBUG: Processing message snippet: {snippet}")
    
    subject = ""
    sender = ""
    for header in headers:
        if header['name'] == 'Subject':
            subject = header['value']
        if header['name'] == 'From':
            sender = header['value']

    if "invite" not in subject.lower() and "invite" not in snippet.lower() and \
       "meeting" not in subject.lower() and "meeting" not in snippet.lower():
        return None

    try:
        import re
        location_match = re.search(r'in ([A-Z][a-z]+(?:\s[A-Z][a-z]+)*)', snippet)
        location = location_match.group(1) if location_match else "Unknown Location"
        
        date_pattern = r'(\d{1,2}/\d{1,2}/\d{2,4})'
        time_pattern = r'(\d{1,2}:\d{2}(?:\s?[APM]{2})?)'
        
        found_date = re.search(date_pattern, snippet)
        found_time = re.search(time_pattern, snippet)
        
        if found_date:
            date_str = found_date.group(1)
            if found_time:
                time_str = found_time.group(1)
                start_time = date_parser.parse(f"{date_str} {time_str}", dayfirst=True)
            else:
                # Time is missing
                return {"error": "missing_details", "sender": sender}
        else:
            # Date is missing
            return {"error": "missing_details", "sender": sender}
            
        end_time = start_time + timedelta(hours=1)
        
        return {
            'summary': f"{subject if subject else 'Meeting'} @ {location}",
            'location': location,
            'start': start_time.isoformat() + 'Z',
            'end': end_time.isoformat() + 'Z',
            'attendees': [{'email': sender}],
            'sender': sender
        }
    except Exception as e:
        print(f"Failed to parse details: {e}")
        return {"error": "missing_details", "sender": sender}

def is_busy(service, start_time, end_time):
    body = {
        "timeMin": start_time,
        "timeMax": end_time,
        "items": [{"id": "primary"}]
    }
    events_result = service.freebusy().query(body=body).execute()
    busy_slots = events_result.get('calendars', {}).get('primary', {}).get('busy', [])
    return len(busy_slots) > 0

def create_event(service, event_details):
    event = {
        'summary': event_details['summary'],
        'location': event_details['location'],
        'start': {'dateTime': event_details['start']},
        'end': {'dateTime': event_details['end']},
        'attendees': event_details['attendees'],
    }
    event = service.events().insert(calendarId='primary', body=event).execute()
    print(f"Event created: {event.get('htmlLink')}")

def send_reply(service, to_email, original_subject, status="busy"):
    if status == "scheduled":
        body_text = "The meeting has been received and successfully scheduled."
    elif status == "missing_details":
        body_text = "Missing details for the meeting (date/time)."
    else:
        body_text = "I'm sorry, I'm busy during that time."
        
    message = {
        'raw': base64.urlsafe_b64encode(
            f"To: {to_email}\r\nSubject: Re: {original_subject}\r\n\r\n{body_text}".encode('utf-8')
        ).decode('utf-8')
    }
    service.users().messages().send(userId='me', body=message).execute()
    print(f"Sent {status} reply to {to_email}")

def main():
    print("Starting Meeting Manager...")
    creds = get_credentials()
    gmail = get_gmail_service(creds)
    calendar = get_calendar_service(creds)

    label_id = find_label_id(gmail, "0-biu")
    if not label_id:
        print("Label '0-biu' not found. Please ensure you have a label named '0-biu' in your Gmail.")
        return

    print(f"Found label '0-biu' (ID: {label_id}). Searching for unread messages...")
    results = gmail.users().messages().list(userId='me', labelIds=[label_id], q='is:unread').execute()
    messages = results.get('messages', [])

    if not messages:
        print("No unread messages found under label '0-biu'.")
        return

    print(f"Found {len(messages)} unread messages. Processing...")
    for msg in messages:
        msg_data = gmail.users().messages().get(userId='me', id=msg['id']).execute()
        details = extract_event_details(msg_data)
        
        subject = ""
        for header in msg_data['payload']['headers']:
            if header['name'] == 'Subject':
                subject = header['value']

        if details and "error" not in details:
            print(f"Found invite: {details['summary']} at {details['start']}")
            if is_busy(calendar, details['start'], details['end']):
                print(f"Slot {details['start']} is busy. Sending busy reply...")
                send_reply(gmail, details['sender'], subject, status="busy")
            else:
                print(f"Slot {details['start']} is free. Creating event...")
                create_event(calendar, details)
                print("Sending confirmation reply...")
                send_reply(gmail, details['sender'], subject, status="scheduled")
        elif details and details.get("error") == "missing_details":
            print(f"Meeting details missing. Sending error reply to {details['sender']}...")
            send_reply(gmail, details['sender'], subject, status="missing_details")
        else:
            print(f"Message {msg['id']} did not match 'invite' criteria.")
        
        # Mark as read
        gmail.users().messages().batchModify(
            userId='me',
            body={
                'ids': [msg['id']],
                'removeLabelIds': ['UNREAD']
            }
        ).execute()
        print(f"Marked message {msg['id']} as read.")
    
    print("Processing complete.")

if __name__ == '__main__':
    main()
