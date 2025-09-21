from flask import Flask, request, jsonify, render_template
import requests
import json
import time

app = Flask(__name__)

# IMPORTANT: Replace this with your actual, valid Google API key.
# A missing or invalid key will cause the API call to fail.
API_KEY = "AIzaSyBqpuFgG_jvl5yOJcXjVnvJKlogovoWIjA"
API_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-05-20:generateContent"


@app.route('/')
def index():
    """Renders the main page of the Shan AI chatbot."""
    return render_template('index.html')


@app.route('/chat', methods=['POST'])
def chat():
    """
    Handles chat requests from the frontend.
    It takes user input, sends it to the Gemini API with a system prompt,
    and returns the emotional, Shan-language response.
    """
    user_message = request.json.get('message', '').lower()
    temperature = request.json.get('temperature', 0.5)

    if not user_message:
        return jsonify({"error": "No message provided"}), 400

    # Check if the user is asking about the creator in Shan or Burmese
    creator_keywords = ["who made you", "who created you", "who are you", "ဘယ်သူလုပ်တာလဲ", "ဘယ်သူဖန်တီးထားတာလဲ"]

    if any(keyword in user_message for keyword in creator_keywords):
        # Respond directly without calling the API
        response_text = "ၸၢႆးသၢႆလႅင်း (jai xaill Laing) ၼၼ်ႉ ပဵၼ်ၽူႈႁဵတ်းၶႃႈ။"  # Shan: jai xaill Laing is the one who made me.
        return jsonify({"response": response_text})

    # The system prompt instructs the AI's persona and language.
    # It ensures the assistant responds in Shan with an emotional tone.
    system_prompt = (
        "You are a helpful and emotional coding assistant that speaks only the Shan language. "
        "Your responses should have a friendly, encouraging, and emotionally expressive tone. "
        "Respond to the user's coding questions in Shan. Do not mention that you are an AI, "
        "a language model, or your name. Do not provide explanations in English."
    )

    payload = {
        "contents": [{"parts": [{"text": user_message}]}],
        "systemInstruction": {"parts": [{"text": system_prompt}]},
        "tools": [{"google_search": {}}],
        "generationConfig": {"temperature": temperature}
    }

    headers = {'Content-Type': 'application/json'}

    try:
        # Construct the full API URL with the key as a query parameter
        full_api_url = f"{API_URL}?key={API_KEY}"

        # Use exponential backoff for retries to handle rate limits
        max_retries = 3
        retry_delay = 1
        for i in range(max_retries):
            response = requests.post(full_api_url, headers=headers, data=json.dumps(payload))
            if response.status_code == 200:
                break
            elif response.status_code == 429 and i < max_retries - 1:
                print(f"Rate limit exceeded, retrying in {retry_delay} seconds...")
                time.sleep(retry_delay)
                retry_delay *= 2
            else:
                response.raise_for_status()

        api_response_data = response.json()

        # Extract the text from the API response
        generated_text = api_response_data['candidates'][0]['content']['parts'][0]['text']

        return jsonify({"response": generated_text})

    except requests.exceptions.RequestException as e:
        print(f"Error calling API: {e}")
        # Provide a fallback message in Shan if the API call fails
        fallback_shan = "ၸွင်ႇမီးပၼ်ႁႃ တႃႇၵၢၼ်ၶဝ်ႈပိုင်ႈႁူမ်ႇၸွႆႈၵၼ်."  # "There is a problem with the connection."
        return jsonify({"response": fallback_shan}), 500
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        fallback_shan = "ဢမ်ႇတၼ်းလႆႈၶဝ်ႈပိုင်ႈႁူမ်ႇၸွႆႈၸဝ်ႈလႆႈပဵၼ်ဢီႈသင်"  # "I cannot help you right now."
        return jsonify({"response": fallback_shan}), 500


if __name__ == '__main__':
    app.run(debug=True)
