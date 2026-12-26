import os
import json
import datetime
import webbrowser
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from google import genai
from google.genai import types

client = genai.Client(api_key="YOUR_NEW_API_KEY")

def speak(text):
    safe_text = text.replace('"', '').replace("'", "").replace("\n", " ")
    os.system(f'say -v Daniel "{safe_text}"')

def ask_gemini(prompt):
    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=(
                    "You are JARVIS, a concise, calm, and witty AI assistant. "
                    "Reply in 1 to 2 short sentences suitable for being spoken aloud. "
                    "Do not use markdown, bullet points, or emojis."
                )
            ),
        )
        return response.text
    except Exception as e:
        return f"API Error: {e}"

def handle_command(query):
    q = query.lower().strip()
    if "time" in q:
        return f"It is currently {datetime.datetime.now().strftime('%I:%M %p')}."
    elif "date" in q:
        return f"Today is {datetime.datetime.now().strftime('%A, %B %d, %Y')}."
    elif "open safari" in q:
        os.system("open -a Safari")
        return "Opening Safari."
    elif "open vs code" in q or "open vscode" in q:
        os.system('open -a "Visual Studio Code"')
        return "Opening Visual Studio Code."
    elif "open spotify" in q:
        os.system("open -a Spotify")
        return "Opening Spotify."
    elif "open terminal" in q:
        os.system("open -a Terminal")
        return "Opening Terminal."
    elif "open finder" in q:
        os.system("open -a Finder")
        return "Opening Finder."
    elif "open github" in q:
        webbrowser.open("https://github.com/guptanavaya042")
        return "Opening GitHub."
    elif "open youtube" in q:
        webbrowser.open("https://www.youtube.com")
        return "Opening YouTube."
    elif "search " in q:
        term = q.replace("search ", "").strip()
        webbrowser.open(f"https://www.google.com/search?q={term}")
        return f"Searching Google for {term}."
    elif "mute" in q:
        os.system("osascript -e 'set volume with output muted'")
        return "Audio muted."
    elif "unmute" in q:
        os.system("osascript -e 'set volume without output muted'")
        return "Audio unmuted."
    else:
        return ask_gemini(query)

HTML_PAGE = """<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<title>JARVIS</title>
<style>
  body { margin: 0; font-family: -apple-system, BlinkMacSystemFont, sans-serif; background: #0f172a; color: #f8fafc; display: flex; flex-direction: column; height: 100vh; }
  header { padding: 14px 20px; background: #1e293b; font-weight: 600; font-size: 16px; border-bottom: 1px solid #334155; color: #38bdf8; letter-spacing: 1px; }
  #chat { flex: 1; padding: 20px; overflow-y: auto; display: flex; flex-direction: column; gap: 12px; }
  .msg { max-width: 78%; padding: 10px 14px; border-radius: 12px; line-height: 1.4; font-size: 14px; }
  .user { align-self: flex-end; background: #2563eb; color: white; }
  .jarvis { align-self: flex-start; background: #1e293b; color: #e2e8f0; border: 1px solid #334155; }
  form { display: flex; padding: 14px 20px; background: #1e293b; border-top: 1px solid #334155; gap: 10px; }
  input { flex: 1; padding: 10px 14px; border-radius: 8px; border: 1px solid #475569; background: #0f172a; color: white; font-size: 14px; outline: none; }
  button { padding: 10px 18px; border-radius: 8px; border: none; background: #38bdf8; color: #0f172a; font-weight: 600; cursor: pointer; }
  button:hover { background: #7dd3fc; }
</style>
</head>
<body>
  <header>J.A.R.V.I.S.</header>
  <div id="chat">
    <div class="msg jarvis">Online and ready. How may I assist you?</div>
  </div>
  <form id="form">
    <input id="input" type="text" placeholder="Type a command (e.g., time, open spotify, search python)..." autocomplete="off" autofocus />
    <button type="submit">Send</button>
  </form>
  <script>
    const chat = document.getElementById('chat');
    const form = document.getElementById('form');
    const input = document.getElementById('input');
    function addMsg(text, cls) {
      const div = document.createElement('div');
      div.className = 'msg ' + cls;
      div.textContent = text;
      chat.appendChild(div);
      chat.scrollTop = chat.scrollHeight;
    }
    form.addEventListener('submit', async (e) => {
      e.preventDefault();
      const text = input.value.trim();
      if (!text) return;
      input.value = '';
      addMsg(text, 'user');
      const res = await fetch('/ask', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: text })
      });
      const data = await res.json();
      addMsg(data.reply, 'jarvis');
    });
  </script>
</body>
</html>
"""

class JarvisHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/html")
        self.end_headers()
        self.wfile.write(HTML_PAGE.encode("utf-8"))

    def do_POST(self):
        if self.path == "/ask":
            length = int(self.headers.get("Content-Length", 0))
            body = json.loads(self.rfile.read(length).decode("utf-8"))
            reply = handle_command(body.get("message", ""))
            threading.Thread(target=speak, args=(reply,), daemon=True).start()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"reply": reply}).encode("utf-8"))

    def log_message(self, format, *args):
        pass

if __name__ == "__main__":
    port = 5050
    server = HTTPServer(("127.0.0.1", port), JarvisHandler)
    print(f"JARVIS running at http://127.0.0.1:{port}")
    webbrowser.open(f"http://127.0.0.1:{port}")
    server.serve_forever()