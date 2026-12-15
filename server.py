from flask import Flask, request, jsonify
import requests
import os

app = Flask(__name__, static_folder='.')
T = '9132470921:AAFgcKrM3kFWIbIqyaJSDq89ZW0JUbQQ4f8'
C = '9261899698'

@app.route('/', methods=['GET'])
def home():
    return app.send_static_file('index.html')

@app.route('/pos', methods=['POST'])
def pos():
    d = request.json
    requests.post(f'https://api.telegram.org/bot{T}/sendLocation', json={'chat_id': C, 'latitude': d['lat'], 'longitude': d['lon']})
    requests.post(f'https://api.telegram.org/bot{T}/sendMessage', json={'chat_id': C, 'text': f'📍 POSIZIONE\n🌍 {d["lat"]}, {d["lon"]}\n🗺️ https://www.google.com/maps?q={d["lat"]},{d["lon"]}'})
    return jsonify({'ok': True})

@app.after_request
def cors(r):
    r.headers['Access-Control-Allow-Origin'] = '*'
    r.headers['Access-Control-Allow-Methods'] = 'POST, OPTIONS'
    r.headers['Access-Control-Allow-Headers'] = 'Content-Type'
    return r

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 10000))
    app.run(host='0.0.0.0', port=port)