import os
from flask import Flask, render_template, request, jsonify, session
from groq import Groq
from dotenv import load_dotenv
import PyPDF2
from io import BytesIO

# Load environment variables
load_dotenv()

# Initialize Flask app
app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "dev-secret-key-change-in-production")

# Initialize Groq client
client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

@app.route('/')
def index():
    """Serve the main page"""
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    """Handle file upload and extract text content"""
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    try:
        # Extract text based on file type
        if file.filename.endswith('.txt'):
            knowledge = file.read().decode('utf-8')
        elif file.filename.endswith('.pdf'):
            knowledge = extract_pdf_text(file)
        else:
            return jsonify({'error': 'Only .txt and .pdf files are supported'}), 400
        
        # Store knowledge in session
        session['knowledge'] = knowledge
        session['conversation_history'] = []
        
        return jsonify({
            'success': True,
            'message': f'Loaded {len(knowledge)} characters from {file.filename}'
        })
    
    except Exception as e:
        return jsonify({'error': f'Error processing file: {str(e)}'}), 500

def extract_pdf_text(file):
    """Extract text from PDF file"""
    pdf_reader = PyPDF2.PdfReader(BytesIO(file.read()))
    text = ""
    for page in pdf_reader.pages:
        text += page.extract_text() + "\n"
    return text

@app.route('/ask', methods=['POST'])
def ask_question():
    """Handle user question and return AI response"""
    data = request.json
    question = data.get('question', '').strip()
    
    if not question:
        return jsonify({'error': 'No question provided'}), 400
    
    # Get knowledge from session
    knowledge = session.get('knowledge', '')
    if not knowledge:
        return jsonify({'error': 'Please upload a knowledge file first'}), 400
    
    # Get conversation history
    conversation_history = session.get('conversation_history', [])
    
    try:
        # Build messages with conversation history
        messages = []
        
        # Add system message with knowledge context
        system_context = f"""You are a helpful assistant. Use the following reference information to answer questions:

{knowledge}

Answer questions based on this information. If the answer isn't in the provided information, say so."""
        
        messages.append({"role": "system", "content": system_context})
        
        # Add conversation history
        for msg in conversation_history:
            messages.append({"role": "user", "content": msg['question']})
            messages.append({"role": "assistant", "content": msg['answer']})
        
        # Add current question
        messages.append({"role": "user", "content": question})
        
        # Call Groq API
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=messages,
            max_tokens=1024
        )
        
        answer = response.choices[0].message.content
        
        # Update conversation history
        conversation_history.append({
            'question': question,
            'answer': answer
        })
        session['conversation_history'] = conversation_history
        
        return jsonify({
            'success': True,
            'answer': answer
        })
    
    except Exception as e:
        return jsonify({'error': f'Error getting response: {str(e)}'}), 500

@app.route('/clear', methods=['POST'])
def clear_conversation():
    """Clear conversation history"""
    session['conversation_history'] = []
    return jsonify({'success': True})

if __name__ == '__main__':
    app.run(debug=True, port=5000)
