\# Notification Microservice



A lightweight RESTful microservice built with Python and Flask for sending task due-date reminders and retrieving per-user notification history.



\## Project Structure



```text

notification\_service/

├── app.py

├── config.json

├── requirements.txt

├── test\_service.py

└── README.md

```



\## Prerequisites \& Setup



1\. Navigate to the `notification\_service` directory:

&#x20;  ```powershell

&#x20;  cd C:\\Users\\muhse\\Projects\\CS361\\notification\_service

&#x20;  ```

2\. Create and activate a Python virtual environment:



&#x20;  \*\*Windows (PowerShell):\*\*

&#x20;  ```powershell

&#x20;  python -m venv .venv

&#x20;  .venv\\Scripts\\Activate.ps1

&#x20;  ```



&#x20;  \*\*macOS / Linux / WSL:\*\*

&#x20;  ```bash

&#x20;  python -m venv .venv

&#x20;  source .venv/bin/activate

&#x20;  ```



3\. Install dependencies:

&#x20;  ```bash

&#x20;  pip install -r requirements.txt

&#x20;  ```



\## Running the Service



Start the Flask development server:



```bash

python app.py

```



By default, the service listens on `http://127.0.0.1:5001`.



\## Configuration (`config.json`)



Notification channels and message templates are defined in `config.json`, allowing updates without changing application code:



```json

{

&#x20; "default\_channel": "email",

&#x20; "channels": {

&#x20;   "email": {

&#x20;     "enabled": true,

&#x20;     "template": "\[Task Reminder] To {recipient}: {message} (Due: {due\_date})"

&#x20;   },

&#x20;   "sms": {

&#x20;     "enabled": true,

&#x20;     "template": "Reminder ({due\_date}): {message}"

&#x20;   },

&#x20;   "in\_app": {

&#x20;     "enabled": true,

&#x20;     "template": "{message} — Due {due\_date}"

&#x20;   }

&#x20; }

}

```



\* `default\_channel`: Used when a `POST /notifications` request does not specify a `channel`.

\* `channels.<name>.enabled`: Controls whether a channel is active (`true` or `false`).

\* `channels.<name>.template`: Supports `{recipient}`, `{message}`, and `{due\_date}` placeholders.



\## API Endpoints



\### 1. Health Check



\* \*\*Method \& Path:\*\* `GET /health`

\* \*\*Description:\*\* Verifies that the service is running.

\* \*\*Response (`200 OK`):\*\*

&#x20; ```json

&#x20; {

&#x20;   "status": "ok"

&#x20; }

&#x20; ```



\### 2. Send Task Due Reminder



\* \*\*Method \& Path:\*\* `POST /notifications`

\* \*\*Description:\*\* Validates input fields, formats the notification using the selected or default channel template, records the notification in user history, and returns a delivery confirmation.

\* \*\*Request Body (`application/json`):\*\*

&#x20; ```json

&#x20; {

&#x20;   "user\_id": "u-101",

&#x20;   "recipient": "ethan@example.com",

&#x20;   "message": "Finish CS361 Sprint 3",

&#x20;   "due\_date": "2026-12-10",

&#x20;   "channel": "email"

&#x20; }

&#x20; ```

&#x20; \*Required fields:\* `user\_id`, `recipient`, `message`, `due\_date` (non-empty strings).  

&#x20; \*Optional field:\* `channel` (defaults to `default\_channel` in `config.json`).



\* \*\*Success Response (`201 Created`):\*\*

&#x20; ```json

&#x20; {

&#x20;   "notification\_id": "7336f626-b352-49eb-a7df-d7509f2dd1ab",

&#x20;   "user\_id": "u-101",

&#x20;   "recipient": "ethan@example.com",

&#x20;   "channel": "email",

&#x20;   "message": "Finish CS361 Sprint 3",

&#x20;   "formatted\_message": "\[Task Reminder] To ethan@example.com: Finish CS361 Sprint 3 (Due: 2026-12-10)",

&#x20;   "due\_date": "2026-12-10",

&#x20;   "status": "delivered",

&#x20;   "created\_at": "2026-12-04T04:05:03.858126+00:00"

&#x20; }

&#x20; ```



\* \*\*Validation Error Response (`400 Bad Request`):\*\*

&#x20; ```json

&#x20; {

&#x20;   "error": "Validation failed",

&#x20;   "details": \[

&#x20;     "'recipient' is required and must be a non-empty string.",

&#x20;     "'message' is required and must be a non-empty string."

&#x20;   ]

&#x20; }

&#x20; ```



\### 3. Retrieve Notification History for User



\* \*\*Method \& Path:\*\* `GET /notifications/<user\_id>`

\* \*\*Description:\*\* Retrieves all notifications recorded for `<user\_id>` in chronological order.

\* \*\*Success Response (`200 OK`):\*\*

&#x20; ```json

&#x20; {

&#x20;   "user\_id": "u-101",

&#x20;   "count": 1,

&#x20;   "notifications": \[

&#x20;     {

&#x20;       "notification\_id": "7336f626-b352-49eb-a7df-d7509f2dd1ab",

&#x20;       "user\_id": "u-101",

&#x20;       "recipient": "ethan@example.com",

&#x20;       "channel": "email",

&#x20;       "message": "Finish CS361 Sprint 3",

&#x20;       "formatted\_message": "\[Task Reminder] To ethan@example.com: Finish CS361 Sprint 3 (Due: 2026-12-10)",

&#x20;       "due\_date": "2026-12-10",

&#x20;       "status": "delivered",

&#x20;       "created\_at": "2026-12-04T04:05:03.858126+00:00"

&#x20;     }

&#x20;   ]

&#x20; }

&#x20; ```

\* \*\*Empty History Response (`200 OK`):\*\* Returns `"count": 0` and `"notifications": \[]` when no notifications exist for `<user\_id>`.



\## Smoke Testing



\### PowerShell



```powershell

$body = @{

&#x20;   user\_id   = "u-101"

&#x20;   recipient = "ethan@example.com"

&#x20;   message   = "Finish CS361 Sprint 3"

&#x20;   due\_date  = "2026-12-10"

} | ConvertTo-Json



Invoke-RestMethod -Uri "\[http://127.0.0.1:5001/notifications](http://127.0.0.1:5001/notifications)" -Method Post -ContentType "application/json" -Body $body

Invoke-RestMethod -Uri "\[http://127.0.0.1:5001/notifications/u-101](http://127.0.0.1:5001/notifications/u-101)" -Method Get

```



\### `curl` / Bash



```bash

curl -X POST \[http://127.0.0.1:5001/notifications](http://127.0.0.1:5001/notifications) \\

&#x20; -H "Content-Type: application/json" \\

&#x20; -d '{"user\_id":"u-101","recipient":"ethan@example.com","message":"Finish CS361 Sprint 3","due\_date":"2026-12-10"}'



curl \[http://127.0.0.1:5001/notifications/u-101](http://127.0.0.1:5001/notifications/u-101)

```



\## Running Automated Tests



Run the test suite targeting `test\_service.py`:



```bash

pytest test\_service.py -v

```



\## Notes \& Limitations



\* Notification records are stored in memory per running application instance and reset when the server restarts.

\* Delivery is simulated in-service with a `"delivered"` status rather than connecting to external email/SMS providers.

