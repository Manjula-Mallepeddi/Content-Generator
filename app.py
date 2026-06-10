import os
import requests
from flask import Flask, request, jsonify, render_template
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("GROQ_API_KEY")

app = Flask(__name__)

def generate_content(topic, tone):
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": "llama-3.3-70b-versatile",
        "messages": [
            {
                "role": "user",
                "content": f"""You are a social media content expert.
Generate posts for the topic: "{topic}"
Tone: {tone}

You MUST respond in exactly this format:

LINKEDIN:
<Write a professional 150 word LinkedIn post with 3 relevant hashtags>

TWITTER:
<Write a punchy tweet under 280 characters with 2 hashtags>

INSTAGRAM:
<Write an engaging Instagram caption with emojis and 5 hashtags>"""
            }
        ]
    }
    response = requests.post(
        "https://api.groq.com/openai/v1/chat/completions",
        headers=headers,
        json=payload
    )
    return response.json()["choices"][0]["message"]["content"]

def parse_content(raw):
    sections = {"LINKEDIN": "", "TWITTER": "", "INSTAGRAM": ""}
    for platform in sections:
        match = raw.split(platform + ":")
        if len(match) > 1:
            next_platforms = [p + ":" for p in sections if p != platform]
            content = match[1]
            for np in next_platforms:
                if np in content:
                    content = content[:content.index(np)]
            sections[platform] = content.strip()
    return sections

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/generate", methods=["POST"])
def generate():
    data = request.get_json()
    topic = data.get("topic", "")
    tone = data.get("tone", "Professional")
    raw = generate_content(topic, tone)
    content = parse_content(raw)
    return jsonify({
        "linkedin": content["LINKEDIN"],
        "twitter": content["TWITTER"],
        "instagram": content["INSTAGRAM"]
    })

if __name__ == "__main__":
    app.run(debug=True)