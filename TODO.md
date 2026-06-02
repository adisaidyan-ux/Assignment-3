# TODO: AI Meeting Manager Implementation

## Phase 1: Google Cloud Console Setup
- [x] **Create a New Project**: Initialize a project in the Google Cloud Console.
- [x] **Enable APIs**: 
    - [x] Gmail API
    - [x] Google Calendar API
- [x] **Configure OAuth Consent Screen**:
    - [x] Set User Type (Internal or External).
    - [x] Add your email address to "Test Users" (required for Testing/External).
    - [x] Define Scopes: `gmail.modify`, `gmail.send`, `calendar`.
- [x] **Create Credentials**:
    - [x] Create an **OAuth 2.0 Client ID** (Application Type: Desktop App).
    - [x] Download the JSON file and rename it to `credentials.json`.

## Phase 2: Local Environment Setup
- [x] **Install UV**: Install the fast Python manager using the PowerShell command.
- [x] **Directory Structure**:
    - [x] Create root project folder.
    - [x] Create `assignment-3/` folder for credentials and tokens.
    - [x] Place `credentials.json` in `assignment-3/`.
- [x] **Dependency Installation**: 
    - [x] The script uses inline metadata. Dependencies are handled automatically by `uv run`.

## Phase 3: Development & Logic
- [x] **Gmail Integration**:
    - [x] Filter messages by label `0-biu`.
    - [x] Filter for `unread` status.
- [x] **Extraction Logic**:
    - [x] Implement regex for Hebrew/English dates (e.g., `9/5/26`).
    - [x] Implement regex for times (e.g., `19:30`, `3:00 PM`).
    - [x] Implement location detection ("in [City]").
- [x] **Calendar Integration**:
    - [x] Implement `freebusy` check to prevent double-booking.
    - [x] Implement `events.insert` to schedule meetings.
- [x] **Communication**:
    - [x] Send "Scheduled" confirmation.
    - [x] Send "Busy" conflict notice.
    - [x] Send "Missing Details" error reply.
- [x] **Finalization**:
    - [x] Implement "Mark as Read" (removing the `UNREAD` label).

## Phase 4: Execution
- [x] Run `uv run meeting_manager.py`.
- [x] Authorize the app via the browser.
- [x] Verify calendar events and email replies.
