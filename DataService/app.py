from flask import Flask, request, jsonify
import uuid

app = Flask(__name__)
db = {}

@app.route('/events', methods=['POST'])
def create():
    data = request.json
    eid = str(uuid.uuid4())
    data['id'] = eid
    data['status'] = 'PENDING'
    db[eid] = data
    return jsonify(data), 201

@app.route('/events/<eid>', methods=['GET'])
def get(eid):
    return jsonify(db.get(eid, {}))

@app.route('/events/<eid>', methods=['PUT'])
def update(eid):
    if eid in db:
        db[eid].update(request.json)
        return jsonify(db[eid])
    return 'Not found', 404

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5003)