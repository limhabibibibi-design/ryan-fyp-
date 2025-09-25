import uvicorn
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, HTMLResponse
from dotenv import load_dotenv

from app.alba_adapter import AlbaAdapter
from app.rag_adapter import Retriever

load_dotenv()

app = FastAPI()
adapter = AlbaAdapter()
retriever = Retriever(k=3)

@app.get("/")
async def index():
    html = """
    <html>
    <head>
      <title>Alba - NYP AI Avatar</title>
      <style>
        body { font-family: sans-serif; padding: 20px; background: #f4f4f4; }
        #chat { max-width: 600px; margin-bottom: 20px; }
        .bubble { padding: 10px 15px; margin: 5px; border-radius: 12px; max-width: 70%; }
        .user { background: #d1e7dd; margin-left: auto; text-align: right; }
        .alba { background: #fff; border: 1px solid #ccc; }
      </style>
    </head>
    <body>
      <h2>Alba - NYP AI Avatar</h2>
      <div id="chat"></div>
      <input id="msg" style="width:70%;" placeholder="Ask Alba something..."/>
      <button onclick="sendMsg()">Send</button>
      <script>
        async function sendMsg() {
          let msg = document.getElementById('msg').value;
          if (!msg.trim()) return;
          let res = await fetch('/api/chat', {
            method:'POST',
            headers:{'Content-Type':'application/json'},
            body: JSON.stringify({message: msg})
          });
          let data = await res.json();
          let chat = document.getElementById('chat');
          chat.innerHTML += '<div class="bubble user"><b>You:</b> ' + msg + '</div>';
          chat.innerHTML += '<div class="bubble alba"><b>Alba:</b> ' + data.answer + '</div>';
          chat.scrollTop = chat.scrollHeight;
          document.getElementById('msg').value = '';
        }
      </script>
    </body>
    </html>
    """
    return HTMLResponse(html)

@app.post("/api/chat")
async def chat(req: Request):
    data = await req.json()
    user_input = data.get("message","").strip()
    if not user_input:
        return JSONResponse({"answer": ""})

    docs = retriever.build_context(user_input)
    answer = adapter.split_reply(user_input, docs)
    return JSONResponse({"answer": answer})

if __name__ == "__main__":
    uvicorn.run("app.server:app", host="0.0.0.0", port=8000, reload=False)
