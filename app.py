import os
import tempfile
import uuid
from flask import Flask, render_template, request, jsonify
from pypdf import PdfReader

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 30 * 1024 * 1024

UPLOAD_DIR = tempfile.gettempdir()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_pdf():
    if 'pdf' not in request.files:
        return jsonify({'error': 'No file part in request'}), 400

    file = request.files['pdf']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400

    if not file.filename.lower().endswith('.pdf'):
        return jsonify({'error': 'Only PDF files are supported'}), 400

    try:
        file_id = str(uuid.uuid4())
        file_path = os.path.join(UPLOAD_DIR, f"{file_id}.pdf")
        file.save(file_path)

        reader = PdfReader(file_path)
        return jsonify({
            'file_id': file_id,
            'total_pages': len(reader.pages),
            'filename': file.filename
        }), 200
    except Exception as e:
        return jsonify({'error': f'Failed to read PDF: {str(e)}'}), 500

@app.route('/page/<file_id>/<int:page_num>', methods=['GET'])
def get_page_text(file_id, page_num):
    file_path = os.path.join(UPLOAD_DIR, f"{file_id}.pdf")
    if not os.path.exists(file_path):
        return jsonify({'error': 'File expired or not found. Please re-upload.'}), 404

    try:
        reader = PdfReader(file_path)
        if page_num < 1 or page_num > len(reader.pages):
            return jsonify({'error': 'Page out of range'}), 400

        text = ' '.join((reader.pages[page_num - 1].extract_text() or '').split())
        if not text:
            return jsonify({
                'page': page_num,
                'text': '',
                'warning': 'No selectable text found on this page (it may be an image/scanned page).'
            }), 200

        return jsonify({'page': page_num, 'text': text}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
