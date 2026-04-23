from flask import Flask, request, jsonify
import requests
import os

app = Flask(__name__)

DATA_SERVICE_URL = os.getenv("DATA_SERVICE_URL", "http://127.0.0.1:5003/events")
SUBMISSION_EVENT_URL = os.getenv(
    "SUBMISSION_EVENT_URL",
    "https://submissfunction-ppifccxogu.cn-hangzhou.fcapp.run",
)

@app.route('/submit', methods=['POST'])
def submit():
    # 1. Receive form data
    form_data = request.form.to_dict()

    # 2. Call Data Service to store the event
    resp = requests.post(DATA_SERVICE_URL, json=form_data)
    if resp.status_code != 201:
        return "Error storing event", 500

    event = resp.json()
    event_id = event['id']

    # 3. Trigger Submission Event Function via HTTP
    try:
        requests.post(
            SUBMISSION_EVENT_URL,
            json={"event_id": event_id},
            timeout=2  # Asynchronous trigger, do not wait for the result
        )
    except Exception as e:
        # Continue execution even if timeout occurs (function has been triggered)
        print(f"Trigger error (ignored): {e}")

    # 4. Return response to the frontend
    return jsonify({"event_id": event_id, "message": "Processing started"})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5002)