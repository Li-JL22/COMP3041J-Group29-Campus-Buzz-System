from flask import Flask, render_template_string, request
import requests
import os

app = Flask(__name__)
WORKFLOW_URL = os.getenv("WORKFLOW_URL", "http://127.0.0.1:5002/submit")
DATA_URL = os.getenv("DATA_URL", "http://127.0.0.1:5003/events")

# English form template
FORM_TEMPLATE = '''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Campus Buzz · Submit Event</title>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: 'Inter', sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 20px;
        }
        .card {
            background: white;
            border-radius: 24px;
            box-shadow: 0 20px 40px rgba(0,0,0,0.15);
            width: 100%;
            max-width: 560px;
            padding: 32px;
            transition: transform 0.2s;
        }
        h2 {
            font-weight: 600;
            font-size: 28px;
            color: #1e293b;
            margin-bottom: 8px;
            display: flex;
            align-items: center;
            gap: 8px;
        }
        .subhead {
            color: #64748b;
            font-size: 15px;
            margin-bottom: 28px;
            border-left: 3px solid #667eea;
            padding-left: 16px;
        }
        .form-group {
            margin-bottom: 20px;
        }
        label {
            display: block;
            font-weight: 500;
            font-size: 14px;
            color: #334155;
            margin-bottom: 6px;
        }
        input, textarea {
            width: 100%;
            padding: 12px 16px;
            font-size: 15px;
            border: 1.5px solid #e2e8f0;
            border-radius: 12px;
            font-family: 'Inter', sans-serif;
            transition: all 0.2s;
            background: #fafbfc;
        }
        input:focus, textarea:focus {
            outline: none;
            border-color: #667eea;
            box-shadow: 0 0 0 4px rgba(102, 126, 234, 0.1);
            background: white;
        }
        textarea {
            min-height: 100px;
            resize: vertical;
        }
        .btn {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            padding: 14px 24px;
            font-size: 16px;
            font-weight: 600;
            border-radius: 12px;
            width: 100%;
            cursor: pointer;
            transition: all 0.2s;
            box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
            margin-top: 8px;
        }
        .btn:hover {
            transform: translateY(-1px);
            box-shadow: 0 8px 20px rgba(102, 126, 234, 0.4);
        }
        .hint {
            font-size: 13px;
            color: #94a3b8;
            margin-top: 4px;
        }
        .footer {
            text-align: center;
            margin-top: 20px;
            color: #94a3b8;
            font-size: 13px;
        }
    </style>
</head>
<body>
    <div class="card">
        <h2>🎓 Campus Buzz</h2>
        <div class="subhead">Submit a campus event · Instant review</div>
        <form action="/submit" method="post">
            <div class="form-group">
                <label>📌 Event Title</label>
                <input type="text" name="title" placeholder="e.g., Spring Career Fair" required>
            </div>
            <div class="form-group">
                <label>📝 Description</label>
                <textarea name="description" placeholder="Please describe the event in detail (at least 40 characters)..." required></textarea>
                <div class="hint">Minimum 40 characters. More details help approval.</div>
            </div>
            <div class="form-group">
                <label>📍 Location</label>
                <input type="text" name="location" placeholder="e.g., Student Center 201" required>
            </div>
            <div class="form-group">
                <label>📅 Date (YYYY-MM-DD)</label>
                <input type="text" name="date" placeholder="2026-06-15" required>
            </div>
            <div class="form-group">
                <label>🧑‍💼 Organizer</label>
                <input type="text" name="organizer" placeholder="e.g., Student Union" required>
            </div>
            <button type="submit" class="btn">✨ Submit for Review</button>
        </form>
        <div class="footer">⚡ Hybrid Cloud · Containers + Serverless</div>
    </div>
</body>
</html>
'''

# English result template
RESULT_TEMPLATE = '''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Result · Campus Buzz</title>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: 'Inter', sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 20px;
        }
        .result-card {
            background: white;
            border-radius: 24px;
            box-shadow: 0 20px 40px rgba(0,0,0,0.15);
            width: 100%;
            max-width: 500px;
            padding: 32px;
            text-align: center;
        }
        .status-badge {
            display: inline-block;
            padding: 8px 20px;
            border-radius: 40px;
            font-weight: 600;
            font-size: 14px;
            margin-bottom: 20px;
        }
        .APPROVED { background: #dcfce7; color: #15803d; }
        .NEEDS_REVISION { background: #fef9c3; color: #a16207; }
        .INCOMPLETE { background: #fee2e2; color: #b91c1c; }
        .PENDING { background: #e0e7ff; color: #3730a3; }
        h2 { font-size: 24px; margin-bottom: 24px; color: #1e293b; }
        .info-grid {
            background: #f8fafc;
            border-radius: 16px;
            padding: 20px;
            margin: 24px 0;
            text-align: left;
        }
        .info-row {
            display: flex;
            padding: 10px 0;
            border-bottom: 1px solid #e2e8f0;
        }
        .info-row:last-child { border-bottom: none; }
        .label {
            width: 100px;
            font-weight: 500;
            color: #64748b;
        }
        .value {
            flex: 1;
            font-weight: 500;
            color: #0f172a;
        }
        .note {
            background: #f1f5f9;
            padding: 14px;
            border-radius: 12px;
            color: #334155;
            margin: 20px 0;
            font-size: 15px;
        }
        .btn {
            display: inline-block;
            background: white;
            border: 1.5px solid #e2e8f0;
            color: #334155;
            padding: 12px 24px;
            border-radius: 12px;
            text-decoration: none;
            font-weight: 500;
            margin: 8px;
            transition: all 0.2s;
        }
        .btn:hover {
            border-color: #667eea;
            color: #667eea;
        }
        .refresh-hint {
            font-size: 13px;
            color: #94a3b8;
            margin-top: 16px;
        }
    </style>
</head>
<body>
    <div class="result-card">
        <h2>📋 Review Result</h2>
        <span class="status-badge {{ status }}">{{ status }}</span>
        <div class="info-grid">
            <div class="info-row">
                <span class="label">Category</span>
                <span class="value">{{ category or '—' }}</span>
            </div>
            <div class="info-row">
                <span class="label">Priority</span>
                <span class="value">{{ priority or '—' }}</span>
            </div>
        </div>
        <div class="note">📌 {{ note or 'Processing, please refresh in a moment...' }}</div>
        <div>
            <a href="/" class="btn">← Submit New Event</a>
            <a href="javascript:location.reload()" class="btn">🔄 Refresh Status</a>
        </div>
        <div class="refresh-hint">If status is PENDING, wait a few seconds and refresh.</div>
    </div>
</body>
</html>
'''

@app.route('/')
def index():
    return render_template_string(FORM_TEMPLATE)

@app.route('/submit', methods=['POST'])
def submit():
    resp = requests.post(WORKFLOW_URL, data=request.form)
    if resp.status_code == 200:
        eid = resp.json()['event_id']
        return f'''
        <!DOCTYPE html>
        <html>
        <head><meta http-equiv="refresh" content="2;url=/result/{eid}"></head>
        <body style="font-family:Inter,sans-serif;background:#f1f5f9;display:flex;justify-content:center;align-items:center;height:100vh;margin:0;">
            <div style="background:white;padding:30px;border-radius:20px;text-align:center;">⏳ Submission received, processing...<br><span style="color:#64748b;">Redirecting in 2 seconds</span></div>
        </body>
        </html>
        '''
    return "Error", 500

@app.route('/result/<eid>')
def result(eid):
    resp = requests.get(f"{DATA_URL}/{eid}")
    event = resp.json()
    return render_template_string(
        RESULT_TEMPLATE,
        status=event.get('status', 'PENDING'),
        category=event.get('category'),
        priority=event.get('priority'),
        note=event.get('note', 'Your event is being processed, please refresh shortly.')
    )

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001)