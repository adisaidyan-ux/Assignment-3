# Technical Architecture Plan: AI Meeting Manager

## 1. System Architecture Overview
The system is a standalone automation agent that bridges Google Workspace services. It operates on a **Stateless Execution Model** with local credential caching.

## 2. Technology Stack
- **Core Engine**: Python 3.12+
- **Dependency Management**: `uv` (inline script metadata format)
- **APIs**:
    - **Gmail API**: For message retrieval, sending, and label management.
    - **Google Calendar API**: For availability checking (`freebusy`) and event creation.
- **Key Libraries**:
    - `google-api-python-client`: Official Google client library.
    - `python-dateutil`: For fuzzy date/time parsing.
    - `google-auth-oauthlib`: Handling OAuth 2.0 flow.

## 3. Component Breakdown

### 3.1. Authentication Module (`get_credentials`)
- **Storage**: `assignment-3/credentials.json` (Client Secret) and `assignment-3/token.json` (User Token).
- **Process**: checks for valid token, refreshes if expired, or initiates local server flow for first-time login.
- **Scopes**: `gmail.modify`, `gmail.send`, `calendar`.

### 3.2. Extraction Module (`extract_event_details`)
- **Strategy**: Multi-stage Regex and Fuzzy Parsing.
- **Input**: Raw Gmail message payload (Snippet/Subject).
- **Logic**:
    1. Filter for "Invite" or "Meeting" keywords.
    2. Extract Location using "in [City]" pattern.
    3. Extract Date using `DD/MM/YY` pattern.
    4. Extract Time using `HH:MM` or `AM/PM` patterns.
    5. Validation: If Date or Time is missing, trigger `missing_details` state.

### 3.3. Decision Engine (`is_busy` & `main`)
- **Workflow**:
    - Fetch unread messages from label `0-biu`.
    - For each message, determine state: `SCHEDULED`, `BUSY`, or `MISSING_DETAILS`.
    - Execute Google Calendar actions based on state.

### 3.4. Communication Module (`send_reply`)
- **Messaging**: Base64 encoded RFC 2822 raw messages.
- **Templates**: Logic-driven strings for dynamic status updates.

## 4. Data Flow Diagram
```mermaid
graph TD
    A[Gmail Inbox] -->|Filter label:0-biu unread| B[Meeting Manager]
    B -->|Regex/Fuzzy| C{Detail Extraction}
    C -->|Missing Date/Time| D[Send Missing Details Email]
    C -->|Success| E[Calendar FreeBusy Query]
    E -->|Slot Occupied| F[Send Busy Email]
    E -->|Slot Free| G[Create Calendar Event]
    G --> H[Send Success Email]
    D --> I[Mark as Read]
    F --> I
    H --> I
```

## 5. Security Measures
- **Local Token Scoping**: Token restricted to specific Gmail and Calendar actions.
- **No Persistence**: Meeting data is processed in-memory and not stored in a local database.
- **Credential Isolation**: Credentials kept in a dedicated folder (`assignment-3`).

## 6. Implementation Roadmap (Maintenance)
- **Phase 1**: Monitor Regex performance on diverse email formats.
- **Phase 2**: Implement exception handling for API rate limits.
- **Phase 3**: Add logging to a file for auditing scheduled events.
