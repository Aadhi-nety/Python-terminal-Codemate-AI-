# app.py
from flask import Flask, render_template, request, jsonify
from terminal_backend import TerminalBackend
import json

app = Flask(__name__)
terminal = TerminalBackend()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/execute', methods=['POST'])
def execute_command():
    data = request.get_json()
    command = data.get('command', '').strip()
    
    if not command:
        return jsonify({'output': '', 'current_dir': terminal.get_current_dir()})
    
    # Execute the command
    output, current_dir = terminal.execute(command)
    
    return jsonify({
        'output': output,
        'current_dir': current_dir
    })

@app.route('/system-info', methods=['GET'])
def get_system_info():
    info = terminal.get_system_info()
    return jsonify(info)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)