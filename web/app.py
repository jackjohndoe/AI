"""Flask web application for MIDE."""

import os
import uuid
import json
from flask import Flask, render_template, request, jsonify, Response, stream_with_context
from werkzeug.utils import secure_filename
from werkzeug.exceptions import RequestEntityTooLarge

from mide.core import MIDE
from mide.config import Config

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = Config.MAX_FILE_SIZE
app.config['SECRET_KEY'] = os.urandom(24)

# Store MIDE instances per session
mide_instances = {}

# Store uploaded file paths by file_id
uploaded_files = {}


def get_mide_instance(session_id: str) -> MIDE:
    """Get or create MIDE instance for a session.
    
    Args:
        session_id: Session identifier
        
    Returns:
        MIDE instance
    """
    if session_id not in mide_instances:
        mide_instances[session_id] = MIDE(session_id=session_id)
    return mide_instances[session_id]


@app.route('/')
def index():
    """Render main page."""
    try:
        return render_template('chat.html')
    except Exception as e:
        return f"Error loading template: {str(e)}", 500

@app.route('/full')
def full_interface():
    """Render full interface with history and file upload."""
    return render_template('index.html')


@app.route('/api/chat', methods=['POST'])
def chat():
    """Handle chat request with streaming response.
    
    Request JSON:
        {
            "message": "user message",
            "session_id": "optional session id",
            "file_ids": ["optional file ids"]
        }
    """
    try:
        data = request.get_json()
        message = data.get('message', '')
        session_id = data.get('session_id') or str(uuid.uuid4())
        file_ids = data.get('file_ids', [])
        
        if not message.strip():
            return jsonify({'error': 'Message is required'}), 400
        
        mide = get_mide_instance(session_id)
        
        # Get file paths from file_ids (files are stored temporarily)
        file_paths = []
        if file_ids:
            for file_id in file_ids:
                if file_id in uploaded_files:
                    file_paths.append(uploaded_files[file_id]['path'])
        
        def generate():
            """Generate streaming response with optimized real-time streaming."""
            try:
                import sys
                # Flush immediately for real-time streaming
                for chunk in mide.chat_stream(message, file_paths):
                    # Yield immediately without buffering
                    chunk_data = f"data: {json.dumps({'content': chunk})}\n\n"
                    yield chunk_data
                    # Force flush for real-time updates
                    sys.stdout.flush()
                yield f"data: {json.dumps({'done': True})}\n\n"
            except Exception as e:
                yield f"data: {json.dumps({'error': str(e)})}\n\n"
        
        return Response(
            stream_with_context(generate()),
            mimetype='text/event-stream',
            headers={
                'Cache-Control': 'no-cache, no-transform',
                'X-Accel-Buffering': 'no',
                'Connection': 'keep-alive',
                'Content-Type': 'text/event-stream; charset=utf-8'
            }
        )
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/upload', methods=['POST'])
def upload_file():
    """Handle file upload.
    
    Returns:
        JSON with file_id and file info
    """
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Validate file
        filename = secure_filename(file.filename)
        _, ext = os.path.splitext(filename)
        
        if ext.lower() not in Config.ALLOWED_EXTENSIONS:
            return jsonify({
                'error': f'File type {ext} not allowed. Allowed: {", ".join(Config.ALLOWED_EXTENSIONS)}'
            }), 400
        
        # Save file temporarily
        upload_dir = os.path.join(os.path.dirname(__file__), 'uploads')
        os.makedirs(upload_dir, exist_ok=True)
        
        file_id = str(uuid.uuid4())
        file_path = os.path.join(upload_dir, f"{file_id}{ext}")
        file.save(file_path)
        
        # Extract text preview
        try:
            mide = MIDE()  # Temporary instance for file handling
            text_preview = mide.file_handler.extract_text(file_path)
            preview = text_preview[:200] + "..." if len(text_preview) > 200 else text_preview
        except Exception as e:
            preview = f"Error reading file: {str(e)}"
        
        # Store file info for later retrieval
        uploaded_files[file_id] = {
            'path': file_path,
            'filename': filename
        }
        
        return jsonify({
            'file_id': file_id,
            'filename': filename,
            'preview': preview
        })
    
    except RequestEntityTooLarge:
        return jsonify({'error': f'File too large. Maximum size: {Config.MAX_FILE_SIZE} bytes'}), 413
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/history', methods=['GET'])
def get_history():
    """Get conversation history for a session.
    
    Query params:
        session_id: Session identifier
    """
    try:
        session_id = request.args.get('session_id')
        if not session_id:
            return jsonify({'error': 'session_id required'}), 400
        
        mide = get_mide_instance(session_id)
        history = mide.get_conversation_history()
        
        # Remove timestamps for cleaner response
        clean_history = [
            {'role': msg['role'], 'content': msg['content']}
            for msg in history
            if msg['role'] != 'system'  # Don't send system messages
        ]
        
        return jsonify({'history': clean_history})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/sessions', methods=['GET'])
def get_sessions():
    """Get all conversation sessions."""
    try:
        mide = MIDE()  # Use default instance to access memory
        sessions = mide.memory.get_all_sessions()
        
        session_list = []
        for session_id in sessions:
            summary = mide.memory.get_conversation_summary(session_id)
            session_list.append({
                'id': session_id,
                'summary': summary
            })
        
        return jsonify({'sessions': session_list})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/clear', methods=['POST'])
def clear_conversation():
    """Clear conversation for a session.
    
    Request JSON:
        {
            "session_id": "session identifier"
        }
    """
    try:
        data = request.get_json()
        session_id = data.get('session_id')
        
        if not session_id:
            return jsonify({'error': 'session_id required'}), 400
        
        mide = get_mide_instance(session_id)
        mide.clear_conversation()
        
        return jsonify({'success': True})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/config', methods=['GET'])
def get_config():
    """Get current configuration."""
    try:
        return jsonify({
            'provider': Config.DEFAULT_PROVIDER,
            'model': Config.get_model_name(),
            'temperature': Config.TEMPERATURE,
            'max_tokens': Config.MAX_TOKENS
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    # Validate API keys
    is_valid, error = Config.validate_api_keys()
    if not is_valid:
        print(f"Warning: {error}")
        print("The server will start, but API calls will fail until API keys are configured.")
        print("Please set your API keys in .env file or environment variables")
    
    app.run(
        host=Config.WEB_HOST,
        port=Config.WEB_PORT,
        debug=Config.DEBUG
    )

