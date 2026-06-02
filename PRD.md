# Product Requirements Document (PRD): AI Meeting Manager

## 1. Project Overview
The **AI Meeting Manager** is a Python-based automation tool designed to streamline the process of scheduling meetings via email. It integrates with Gmail and Google Calendar to autonomously read incoming invitations, extract scheduling details (date, time, location), check for calendar availability, and manage communications with the meeting organizer.

---

## 2. Target Audience
- Busy professionals managing multiple meeting requests.
- Small teams looking for an automated "virtual assistant" for scheduling.
- Users of the Google Workspace ecosystem.

---

## 3. Key Features

### 3.1. Gmail Integration
- **Label-Specific Processing**: Only processes emails tagged with the specific label `"0-biu"`.
- **Unread Filter**: Exclusively targets unread messages to prevent redundant processing.
- **Auto-Read**: Automatically marks messages as "read" once they have been analyzed and handled.

### 3.2. Intelligent Extraction
- **Natural Language Parsing**: Uses regex and fuzzy logic (via `dateutil`) to identify meeting details from free-text email bodies.
- **Mandatory Fields**: Strictly requires both a **Date** and a **Time**. 
- **Location Support**: Extracts meeting locations (e.g., "in Tel Aviv") to populate the calendar event.

### 3.3. Calendar Management
- **Availability Check**: Queries the Google Calendar `freebusy` service to check if the requested time slot is occupied.
- **Automated Scheduling**: Creates a new calendar event if the slot is free, including the sender as an attendee and adding the location.

### 3.4. Automated Communication
- **Confirmation Reply**: Sends a success email (*"The meeting has been received and successfully scheduled"*) when an event is created.
- **Busy Reply**: Sends a conflict email (*"I'm sorry, I'm busy during that time"*) if the slot is occupied.
- **Error Handling**: Sends a "missing details" email (*"Missing details for the meeting (date/time)"*) if the invitation is incomplete.

---

## 4. Technical Architecture
- **Language**: Python 3.10+
- **Environment**: Managed via `uv` (Fast Python package installer and resolver).
- **APIs**:
    - Gmail API v1
    - Google Calendar API v3
- **Authentication**: OAuth 2.0 (using `credentials.json` and `token.json` stored in `assignment-3/`).
- **Libraries**:
    - `google-api-python-client`: Communication with Google services.
    - `python-dateutil`: Robust date and time parsing.

---

## 5. User Workflow
1. **Trigger**: User receives an email and labels it `"0-biu"`.
2. **Execution**: The user runs the script via `uv run meeting_manager.py`.
3. **Analysis**:
    - Script finds the unread email.
    - Script extracts Date, Time, and Location.
4. **Validation**:
    - **If details are missing**: Reply with "Missing details" error.
    - **If slot is busy**: Reply with "Busy" message.
    - **If slot is free**: Create Calendar event + Reply with "Scheduled" confirmation.
5. **Finalization**: Message is marked as read.

---

## 6. Security & Privacy
- **OAuth Scopes**: Uses minimal required scopes (`gmail.modify`, `gmail.send`, `calendar`).
- **Credential Storage**: Sensitive tokens are stored locally in the `assignment-3/` directory and are not hardcoded.

---

## 7. Future Enhancements
- Support for attachment parsing (e.g., `.ics` files).
- Multi-calendar support.
- Integration with LLMs (e.g., Gemini) for even more accurate natural language understanding.
