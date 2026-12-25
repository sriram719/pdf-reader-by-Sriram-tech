import os
import pymupdf
from flask import Flask, render_template, request, jsonify
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 2 * 1024 * 1024 * 1024

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_pdf():
    if 'pdf' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400

    file = request.files['pdf']
    if file.filename == '' or not file.filename.lower().endswith('.pdf'):
        return jsonify({'error': 'Please upload a valid PDF file'}), 400

    filename = secure_filename(file.filename)
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)

    with open(filepath, 'wb') as f:
        while True:
            chunk = file.stream.read(4096 * 1024)
            if not chunk:
                break
            f.write(chunk)

    with pymupdf.open(filepath) as doc:
        total_pages = len(doc)

    return jsonify({'filename': filename, 'total_pages': total_pages})

@app.route('/get_page/<filename>/<int:page_num>', methods=['GET'])
def get_page(filename, page_num):
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], secure_filename(filename))
    if not os.path.exists(filepath):
        return jsonify({'error': 'File not found'}), 404

    with pymupdf.open(filepath) as doc:
        if page_num < 1 or page_num > len(doc):
            return jsonify({'error': 'Page out of range'}), 400

        page = doc[page_num - 1]
        text = page.get_text("text", sort=True)

    return jsonify({
        'page_num': page_num,
        'total_pages': len(doc),
        'text': text.strip()
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
