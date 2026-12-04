# Notification Microservice

A lightweight RESTful microservice built with Python and Flask for sending task due-date reminders and retrieving per-user notification history[cite: 5].

## Project Structure

```text
notification_service/
├── app.py
├── config.json
├── requirements.txt
├── test_service.py
└── README.md
```

## Prerequisites & Setup

1. Navigate to the `notification_service` directory:
   ```powershell
   cd C:\Users\muhse\Projects\CS361\notification_service
   ```
2. Create and activate a Python virtual environment:

   **Windows (PowerShell):**
   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   ```

   **macOS / Linux / WSL:**
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Running the Service

Start the Flask development server:

```bash
python app.py
```

By default, the service listens on `http://127.0.0.1:5001`[cite: 5].

## Configuration (`config.json`)

Notification channels and message templates are defined in `config.json`, allowing updates without changing application code:

```json
{
  "default_channel": "email",
  "channels": {
    "email": {
      "enabled": true,
      "template": "[Task Reminder] To {recipient}: {message} (Due: {due_date})"
    },
    "sms": {
      "enabled": true,
      "template": "Reminder ({due_date}): {message}"
    },
    "in_app": {
      "enabled": true,
      "template": "{message} — Due {due_date}"
    }
  }
}
```

* `default_channel`: Used when a `POST /notifications` request does not specify a `channel`
* `channels.<name>.enabled`: Controls whether a channel is active (`true` or `false`)
* `channels.<name>.template`: Supports `{recipient}`, `{message}`, and `{due_date}` placeholders[cite: 5]

## API Endpoints

### 1. Health Check

* **Method & Path:** `GET /health`
* **Description:** Verifies that the service is running
* **Response (`200 OK`):**
  ```json
  {
    "status": "ok"
  }
  ```

### 2. Send Task Due Reminder

* **Method & Path:** `POST /notifications`
* **Description:** Validates input fields, formats the notification using the selected or default channel template, records the notification in user history, and returns a delivery confirmation
* **Request Body (`application/json`):**
  ```json
  {
    "user_id": "u-101",
    "recipient": "ethan@example.com",
    "message": "Finish CS361 Sprint 3",
    "due_date": "2026-12-10",
    "channel": "email"
  }
  ```
  *Required fields:* `user_id`, `recipient`, `message`, `due_date` (non-empty strings).  
  *Optional field:* `channel` (defaults to `default_channel` in `config.json`).

* **Success Response (`201 Created`):**
  ```json
  {
    "notification_id": "7336f626-b352-49eb-a7df-d7509f2dd1ab",
    "user_id": "u-101",
    "recipient": "ethan@example.com",
    "channel": "email",
    "message": "Finish CS361 Sprint 3",
    "formatted_message": "[Task Reminder] To ethan@example.com: Finish CS361 Sprint 3 (Due: 2026-12-10)",
    "due_date": "2026-12-10",
    "status": "delivered",
    "created_at": "2026-12-04T04:05:03.858126+00:00"
  }
  ```

* **Validation Error Response (`400 Bad Request`):**
  ```json
  {
    "error": "Validation failed",
    "details": [
      "'recipient' is required and must be a non-empty string.",
      "'message' is required and must be a non-empty string."
    ]
  }
  ```

### 3. Retrieve Notification History for User

* **Method & Path:** `GET /notifications/<user_id>`
* **Description:** Retrieves all notifications recorded for `<user_id>` in chronological order
* **Success Response (`200 OK`):**
  ```json
  {
    "user_id": "u-101",
    "count": 1,
    "notifications": [
      {
        "notification_id": "7336f626-b352-49eb-a7df-d7509f2dd1ab",
        "user_id": "u-101",
        "recipient": "ethan@example.com",
        "channel": "email",
        "message": "Finish CS361 Sprint 3",
        "formatted_message": "[Task Reminder] To ethan@example.com: Finish CS361 Sprint 3 (Due: 2026-12-10)",
        "due_date": "2026-12-10",
        "status": "delivered",
        "created_at": "2026-12-04T04:05:03.858126+00:00"
      }
    ]
  }
  ```
* **Empty History Response (`200 OK`):** Returns `"count": 0` and `"notifications": []` when no notifications exist for `<user_id>`[cite: 5]

## Smoke Testing

### PowerShell

```powershell
$body = @{
    user_id   = "u-101"
    recipient = "ethan@example.com"
    message   = "Finish CS361 Sprint 3"
    due_date  = "2026-12-10"
} | ConvertTo-Json

Invoke-RestMethod -Uri "[http://127.0.0.1:5001/notifications](http://127.0.0.1:5001/notifications)" -Method Post -ContentType "application/json" -Body $body
Invoke-RestMethod -Uri "[http://127.0.0.1:5001/notifications/u-101](http://127.0.0.1:5001/notifications/u-101)" -Method Get
```

### `curl` / Bash

```bash
curl -X POST [http://127.0.0.1:5001/notifications](http://127.0.0.1:5001/notifications) \
  -H "Content-Type: application/json" \
  -d '{"user_id":"u-101","recipient":"ethan@example.com","message":"Finish CS361 Sprint 3","due_date":"2026-12-10"}'

curl [http://127.0.0.1:5001/notifications/u-101](http://127.0.0.1:5001/notifications/u-101)
```

## Running Automated Tests

Run the test suite targeting `test_service.py`:

```bash
pytest test_service.py -v
```

## Notes & Limitations

* Notification records are stored in memory per running application instance and reset when the server restarts
* Delivery is simulated in-service with a `"delivered"` status rather than connecting to external email/SMS providers[cite: 5]