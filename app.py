import os
import json
import uuid
import re
from flask import Flask, request, jsonify, render_template
import google.generativeai as genai
from dotenv import load_dotenv
import random
from werkzeug.utils import secure_filename


load_dotenv()


app = Flask(__name__)


UPLOAD_FOLDER = 'uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER


api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise ValueError("GEMINI_API_KEY not found. Please set it in your .env file.")
genai.configure(api_key=api_key)


try:
    with open('faqs.json', 'r') as f:
        faqs_data = json.load(f)['faqs']
except FileNotFoundError:
    print("CRITICAL ERROR: faqs.json not found. The bot will not answer FAQ questions.")
    faqs_data = []

sessions = {}


def handle_greeting(query):
    """Checks for simple greetings."""
    greetings = ["hi", "hello", "hey", "greetings", "good morning", "good afternoon"]
    if query.lower().strip() in greetings:
        responses = ["Hello! How can I help you today?", "Hi there! What can I do for you?"]
        return random.choice(responses)
    return None

def find_faq_answer(query):
    """Finds the best FAQ match using keyword similarity (Jaccard similarity)."""
    query_lower = query.lower()
    best_score = 0
    best_answer = None

    stop_words = {'a', 'an', 'the', 'is', 'in', 'it', 'of', 'for', 'what', 'how', 'do', 'i', 'my', 'can', 'you', 'your'}
    query_words = set(re.findall(r'\b\w+\b', query_lower))
    query_keywords = query_words - stop_words

    if not query_keywords:
        return None

    for faq in faqs_data:
        faq_words = set(re.findall(r'\b\w+\b', faq['question'].lower()))
        faq_keywords = faq_words - stop_words
        if not faq_keywords:
            continue

        common_keywords = query_keywords.intersection(faq_keywords)
        score = len(common_keywords) / len(query_keywords.union(faq_keywords))
        
        if score > best_score:
            best_score = score
            best_answer = faq['answer']

    if best_score >= 0.5:
        return best_answer
    
    return None

def get_gemini_response(conversation_history, attached_file_info=None):
    """Handles escalation to the Gemini API."""
    if attached_file_info:
        file_ack = f"The user has attached a file named '{attached_file_info}'."
        conversation_history.append({"role": "user", "content": file_ack})

    system_prompt = (
        "You are a helpful customer support assistant. A user's query could not be answered by our FAQ bot. "
        "Politely inform the user that you are connecting them to a human agent and that they should wait. "
        "Then, provide a brief summary of the user's conversation so far for the human agent. "
        "If a file was attached, mention it in the summary."
    )
    
    messages = [{"role": "user", "parts": [system_prompt]}]
    for message in conversation_history:
        role = "model" if message["role"] == "assistant" else "user"
        messages.append({"role": role, "parts": [message["content"]]})

    try:
        model = genai.GenerativeModel('models/gemini-pro-latest') 
        chat = model.start_chat(history=messages[:-1])
        response = chat.send_message(messages[-1]['parts'])
        return response.text
    except Exception as e:
        print(f"Error communicating with Gemini API: {e}")
        return "I apologize, but I'm having trouble connecting to our advanced support system."


@app.route('/')
def index():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    user_query = request.form.get('query')
    session_id = request.form.get('session_id')
    file = request.files.get('file')
    attached_file_info = None

    if not user_query and not file:
        return jsonify({"error": "No query or file provided."}), 400

    if not session_id or session_id not in sessions:
        session_id = str(uuid.uuid4())
        sessions[session_id] = []
    
    if file:
        filename = secure_filename(file.filename)
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
        attached_file_info = filename

    if user_query:
        sessions[session_id].append({"role": "user", "content": user_query})

    answer = None
    if user_query:
        answer = handle_greeting(user_query)
        if not answer:
            answer = find_faq_answer(user_query)
    
    if not answer:
        answer = get_gemini_response(sessions[session_id], attached_file_info)
    
    sessions[session_id].append({"role": "assistant", "content": answer})
    return jsonify({"response": answer, "session_id": session_id})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)