from flask import Flask, jsonify
import os

app = Flask(__name__)

@app.route('/', methods=['GET'])
def get_data():
    """Read and return data from file.txt"""
    file_path = '/data/output/file.txt'
    
    try:
        if not os.path.exists(file_path):
            return jsonify({'error': 'File not found'}), 404
        
        with open(file_path, 'r') as f:
            content = f.read()
            content = content.replace('\n', '<br>')  # Replace newlines with <br> for HTML display
        
        return content, 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'healthy'}), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080, debug=False)