# AI Meeting Manager: Autonomous Assistant

## Project Overview
The **AI Meeting Manager** is an autonomous assistant designed to handle the logistical overhead of scheduling meetings. By integrating directly with your **Gmail** and **Google Calendar**, the system monitors specific incoming requests, parses them for intent and scheduling details, and manages your calendar availability without human intervention.

The project is built for reliability and precision, ensuring that only complete invitations are scheduled and that conflicts are handled gracefully with professional email replies.

---

## Run Instructions

This project uses **[uv](https://github.com/astral-sh/uv)** for high-performance dependency management.

### 1. Prerequisites
- Ensure you have a `credentials.json` file in a folder named `assignment-3` at the root of the project.
- Ensure the label `0-biu` exists in your Gmail.

### 2. Setup Environment
To synchronize your environment and install all necessary dependencies (Google API clients, dateutil, etc.), run:
```bash
uv sync
```

### 3. Execute the Program
To run the autonomous agent and process your unread meeting invitations:
```bash
uv run main.py
```
*Note: On the first run, a browser window will open for OAuth 2.0 authorization.*

---

## Autonomous Management & LLM Logic

### How the Autonomous Agent Works
The agent functions as a **Decision Engine**. It doesn't just "read" emails; it performs **Autonomous Journal Management** by:
1.  **Sensing**: Scanning for unread messages with the `0-biu` label.
2.  **Perceiving**: Identifying "Meeting" or "Invite" intent.
3.  **Parsing**: Extracting the *Who*, *When*, and *Where* from free-text using heuristic and fuzzy logic.
4.  **Acting**: Communicating with Google Calendar to verify status and executing Gmail API calls to reply and mark tasks as finished.

### Future LLM Integration
While the current version uses robust **Regex and Dateutil** for extraction, it is architected for seamless **LLM (Large Language Model)** integration (such as Google Gemini). 

To transition to full LLM management:
- Replace the `extract_event_details` function with a prompt-based call to an LLM.
- The LLM can interpret complex natural language like *"Let's meet sometime next Tuesday afternoon if I'm free, otherwise Friday morning"*—which goes beyond simple pattern matching.
- The LLM acts as the "brain," while the existing Google API modules serve as the "hands" that perform the actions.

---

## Folder Structure
- `main.py`: The core autonomous logic.
- `PRD.md`: Product Requirements Document.
- `PLAN.md`: Technical Architecture Plan.
- `TODO.md`: Implementation checklist.
- `assignment-3/`: Storage for your API credentials and authentication tokens.
