from flask import Flask, request, jsonify, send_from_directory, session
import json
import os

app = Flask(__name__, static_folder='.')
app.secret_key = 'vishvas_library_secret_2024'

CONFIG_FILE = os.path.join(os.path.dirname(__file__), 'config.json')

def read_config():
    with open(CONFIG_FILE, 'r') as f:
        return json.load(f)

def write_config(data):
    with open(CONFIG_FILE, 'w') as f:
        json.dump(data, f, indent=2)

@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

@app.route('/admin')
def admin():
    return send_from_directory('.', 'admin.html')

@app.route('/api/verify', methods=['POST'])
def verify():
    data = request.json
    config = read_config()
    if data.get('code') == config['access_code']:
        return jsonify({'success': True, 'wifi_name': config['wifi_name'], 'wifi_password': config['wifi_password']})
    return jsonify({'success': False, 'message': 'Galat code! Dobara try karein.'})

@app.route('/api/admin/login', methods=['POST'])
def admin_login():
    data = request.json
    config = read_config()
    if data.get('password') == config['admin_password']:
        session['admin'] = True
        return jsonify({'success': True})
    return jsonify({'success': False, 'message': 'Galat admin password!'})

@app.route('/api/admin/logout', methods=['POST'])
def admin_logout():
    session.pop('admin', None)
    return jsonify({'success': True})

@app.route('/api/admin/config', methods=['GET'])
def get_config():
    if not session.get('admin'):
        return jsonify({'success': False, 'message': 'Unauthorized'}), 401
    config = read_config()
    return jsonify({'success': True, 'config': config})

@app.route('/api/admin/update', methods=['POST'])
def update_config():
    if not session.get('admin'):
        return jsonify({'success': False, 'message': 'Unauthorized'}), 401
    data = request.json
    config = read_config()
    if data.get('access_code'):
        config['access_code'] = data['access_code']
    if data.get('wifi_password'):
        config['wifi_password'] = data['wifi_password']
    if data.get('wifi_name'):
        config['wifi_name'] = data['wifi_name']
    if data.get('admin_password'):
        config['admin_password'] = data['admin_password']
    write_config(config)
    return jsonify({'success': True, 'message': 'Config update ho gaya!'})

if __name__ == '__main__':
    # Render ke liye host aur port fix
    port = int(os.environ.get('PORT', 10000))
    app.run(host='0.0.0.0', port=port)
