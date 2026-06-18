from flask import Flask, render_template, request, jsonify
import json
import os
from datetime import datetime

app = Flask(__name__)

HISTORY_FILE = os.path.join(os.path.dirname(__file__), 'static', 'history.json')


def load_history():
    """Load calculation history from JSON file."""
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, 'r') as f:
            return json.load(f)
    return []


def save_history(history):
    """Save calculation history to JSON file."""
    os.makedirs(os.path.dirname(HISTORY_FILE), exist_ok=True)
    with open(HISTORY_FILE, 'w') as f:
        json.dump(history, f, indent=4)


@app.route('/')
def index():
    """Render the main calculator page."""
    history = load_history()
    return render_template('index.html', history=history)


@app.route('/calculate', methods=['POST'])
def calculate():
    """Perform a calculation and save it to history."""
    try:
        data = request.get_json()
        expression = data.get('expression', '')
        result = eval(expression)
        result_str = str(result)

        entry = {
            'expression': expression,
            'result': result_str,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }

        history = load_history()
        history.append(entry)

        if len(history) > 50:
            history = history[-50:]

        save_history(history)

        return jsonify({
            'success': True,
            'result': result_str,
            'entry': entry,
            'history': history
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400


@app.route('/clear-history', methods=['POST'])
def clear_history():
    """Clear all calculation history."""
    save_history([])
    return jsonify({'success': True, 'message': 'History cleared successfully.'})


@app.route('/delete-entry', methods=['POST'])
def delete_entry():
    """Delete a specific history entry by index."""
    data = request.get_json()
    index = data.get('index', -1)

    history = load_history()
    if 0 <= index < len(history):
        removed = history.pop(index)
        save_history(history)
        return jsonify({
            'success': True,
            'removed': removed,
            'history': history
        })

    return jsonify({'success': False, 'error': 'Invalid index.'}), 400


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
