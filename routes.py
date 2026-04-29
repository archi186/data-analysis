import os
import pandas as pd
from flask import Blueprint, jsonify, request, send_file
from werkzeug.utils import secure_filename
from models import db, DataFile, DataAnalysis
from utils import analyze_data, clean_data, generate_plot

api = Blueprint('api', __name__)

UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

@api.route('/hello')
def hello():
    return jsonify({'message': 'Hello'})

@api.route('/users')
def get_users():
    from models import User
    users = User.query.all()
    return jsonify([{'id': u.id, 'name': u.name, 'email': u.email} for u in users])

@api.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400

    if not file.filename.endswith(('.csv', '.xlsx')):
        return jsonify({'error': 'Unsupported file type. Use CSV or Excel'}), 415

    filename = secure_filename(file.filename)
    file_path = os.path.join(UPLOAD_FOLDER, filename)
    file.save(file_path)

    data_file = DataFile(
        filename=filename,
        file_path=file_path,
        file_type='csv' if filename.endswith('.csv') else 'excel'
    )
    db.session.add(data_file)
    db.session.commit()

    return jsonify({'message': 'File uploaded successfully', 'file_id': data_file.id}), 201

@api.route('/data/stats', methods=['GET'])
def get_stats():
    file_id = request.args.get('file_id', type=int)
    if not file_id:
        return jsonify({'error': 'file_id parameter is required'}), 400

    data_file = DataFile.query.get(file_id)
    if not data_file:
        return jsonify({'error': 'File not found'}), 404

    try:
        df = pd.read_csv(data_file.file_path) if data_file.file_type == 'csv' else pd.read_excel(data_file.file_path)
        stats = analyze_data(df)

        analysis = DataAnalysis(file_id=file_id, analysis_type='stats', results=stats)
        db.session.add(analysis)
        db.session.commit()
        return jsonify(stats)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@api.route('/data/clean', methods=['GET'])
def clean_data_endpoint():
    file_id = request.args.get('file_id', type=int)
    if not file_id:
        return jsonify({'error': 'file_id parameter is required'}), 400

    data_file = DataFile.query.get(file_id)
    if not data_file:
        return jsonify({'error': 'File not found'}), 404

    try:
        df = pd.read_csv(data_file.file_path) if data_file.file_type == 'csv' else pd.read_excel(data_file.file_path)
        cleaned_df = clean_data(df)
        cleaned_file_path = os.path.join(UPLOAD_FOLDER, f'cleaned_{data_file.filename}')
        if data_file.file_type == 'csv':
            cleaned_df.to_csv(cleaned_file_path, index=False)
        else:
            cleaned_df.to_excel(cleaned_file_path, index=False)
        return send_file(cleaned_file_path, as_attachment=True)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@api.route('/data/plot', methods=['GET'])
def get_plot():
    file_id = request.args.get('file_id', type=int)
    if not file_id:
        return jsonify({'error': 'file_id parameter is required'}), 400
    data_file = DataFile.query.get(file_id)
    if not data_file:
        return jsonify({'error': 'File not found'}), 404
    try:
        df = pd.read_csv(data_file.file_path) if data_file.file_type == 'csv' else pd.read_excel(data_file.file_path)
        plot_base64 = generate_plot(df)

        if plot_base64:
            return jsonify({
                'file_id': file_id,
                'plot': plot_base64,
                'format': 'png'
            })
        else:
            return jsonify({'error': 'No numeric data to plot'}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500
