import base64
import json
from flask import Flask, render_template, request
from worker import speech_to_text, text_to_speech, openai_process_message
from flask_cors import CORS
import os

app = Flask(__name__)
cors = CORS(app, resources={r"/*": {"origins": "*"}})


@app.route('/', methods=['GET'])
def index():
    return render_template('index.html')


@app.route('/speech-to-text', methods=['POST'])
def speech_to_text_route():
    print("processing speech-to-text")
    audio_binary = request.data  # Get raw audio data from frontend
    text = speech_to_text(audio_binary)  # Convert audio → text
    response = app.response_class(
        response=json.dumps({'text': text}),  # Wrap the text in JSON
        status=200,  # HTTP status 200 = OK
        mimetype='application/json'  # Tell browser it’s JSON
    )
    print(response)
    print(response.data)
    return response



@app.route('/process-message', methods=['POST'])
def process_message_route():
    user_message = request.json['userMessage']  # Get user’s text
    print('user_message', user_message)
    voice = request.json['voice']  # Get preferred voice
    print('voice', voice)

    openai_response_text = openai_process_message(user_message)  # GPT-3 response

    # Remove empty lines
    openai_response_text = os.linesep.join([s for s in openai_response_text.splitlines() if s])

    openai_response_speech = text_to_speech(openai_response_text, voice)  # Convert text → speech

    # Encode audio to base64 so JSON can send it
    openai_response_speech = base64.b64encode(openai_response_speech).decode('utf-8')

    # Send JSON response back to frontend
    response = app.response_class(
        response=json.dumps({
            "openaiResponseText": openai_response_text,
            "openaiResponseSpeech": openai_response_speech
        }),
        status=200,
        mimetype='application/json'
    )
    print(response)
    return response



if __name__ == "__main__":
    app.run(port=8000, host='0.0.0.0')
