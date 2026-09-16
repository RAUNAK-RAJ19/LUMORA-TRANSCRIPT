import os
import json
import urllib.parse
import traceback

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    if os.path.exists(".env"):
        with open(".env", "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    key, value = line.split("=", 1)
                    os.environ.setdefault(key.strip(), value.strip().strip("'\""))

from utils.audio_processor import get_youtube_info, extract_youtube_id
from main import run_pipeline
from core.rag_engine import ask_question

# Global Session Memory
SESSION_DATA = {
    "rag_chain": None,
    "transcript": "",
    "title": "",
    "summary": "",
    "action_items": "",
    "key_decisions": "",
    "open_questions": "",
    "key_talks": "",
    "metadata": {}
}


def handle_metadata(url: str):
    if not url:
        return {"error": "URL cannot be empty"}, 400
    info = get_youtube_info(url)
    return {"success": True, "metadata": info}, 200


def handle_process(source: str, language: str = "english"):
    if not source:
        return {"error": "Video source / YouTube URL is required"}, 400

    try:
        # Reset previous session data clean
        SESSION_DATA["rag_chain"] = None
        SESSION_DATA["transcript"] = ""
        SESSION_DATA["title"] = ""
        SESSION_DATA["summary"] = ""
        SESSION_DATA["action_items"] = ""
        SESSION_DATA["key_decisions"] = ""
        SESSION_DATA["open_questions"] = ""
        SESSION_DATA["key_talks"] = ""
        SESSION_DATA["metadata"] = {}

        metadata = {}
        if source.startswith("http://") or source.startswith("https://"):
            metadata = get_youtube_info(source)

        results = run_pipeline(source, language)

        SESSION_DATA["rag_chain"] = results.get("rag_chain")
        SESSION_DATA["transcript"] = results.get("transcript", "")
        SESSION_DATA["title"] = results.get("title", "")
        SESSION_DATA["summary"] = results.get("summary", "")
        SESSION_DATA["action_items"] = results.get("action_items", "")
        SESSION_DATA["key_decisions"] = results.get("key_decisions", "")
        SESSION_DATA["open_questions"] = results.get("open_questions", "")
        SESSION_DATA["key_talks"] = results.get("key_talks", "")
        SESSION_DATA["metadata"] = metadata

        return {
            "success": True,
            "title": results.get("title"),
            "transcript": results.get("transcript"),
            "summary": results.get("summary"),
            "action_items": results.get("action_items"),
            "key_decisions": results.get("key_decisions"),
            "open_questions": results.get("open_questions"),
            "key_talks": results.get("key_talks"),
            "metadata": metadata
        }, 200
    except Exception as e:
        print(f"Error during processing: {e}")
        traceback.print_exc()
        return {"error": str(e)}, 500


def handle_chat(question: str):
    if not question:
        return {"error": "Question cannot be empty"}, 400

    rag_chain = SESSION_DATA.get("rag_chain")
    if not rag_chain:
        return {
            "success": False,
            "answer": "No video transcript processed yet. Please paste a YouTube video link above and click **Analyze Video** first!"
        }, 200

    try:
        answer = ask_question(rag_chain, question)
        return {"success": True, "answer": answer}, 200
    except Exception as e:
        print(f"RAG Chat error: {e}")
        return {"error": str(e)}, 500


# Check if FastAPI is available, else use Python Standard Library HTTP Server
try:
    from fastapi import FastAPI, HTTPException
    from fastapi.middleware.cors import CORSMiddleware
    from fastapi.staticfiles import StaticFiles
    from fastapi.responses import FileResponse
    from pydantic import BaseModel
    import uvicorn

    app = FastAPI(title="LUMORA AI API", version="1.0.0")

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    class MetadataRequest(BaseModel):
        url: str

    class ProcessRequest(BaseModel):
        source: str
        language: str = "english"

    class ChatRequest(BaseModel):
        question: str

    @app.get("/api/status")
    def status():
        return {
            "status": "online",
            "service": "LUMORA AI Backend Engine (FastAPI)",
            "rag_active": SESSION_DATA["rag_chain"] is not None
        }

    @app.post("/api/metadata")
    def fetch_metadata_api(req: MetadataRequest):
        res, code = handle_metadata(req.url)
        if code != 200:
            raise HTTPException(status_code=code, detail=res.get("error"))
        return res

    @app.post("/api/process")
    def process_video_api(req: ProcessRequest):
        res, code = handle_process(req.source, req.language)
        if code != 200:
            raise HTTPException(status_code=code, detail=res.get("error"))
        return res

    @app.post("/api/chat")
    def chat_api(req: ChatRequest):
        res, code = handle_chat(req.question)
        if code != 200:
            raise HTTPException(status_code=code, detail=res.get("error"))
        return res

    os.makedirs("static", exist_ok=True)
    app.mount("/static", StaticFiles(directory="static"), name="static")

    @app.get("/")
    def serve_frontend():
        return FileResponse("static/index.html")

    def start_server():
        print("\n🚀 Starting LUMORA AI Web Server (FastAPI Engine) on http://localhost:8000 ...\n")
        uvicorn.run(app, host="0.0.0.0", port=8000)

except ImportError:
    # Standard Library HTTP Server Fallback (Zero Extra Dependencies)
    import http.server
    import socketserver

    class LumoraHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
        def do_GET(self):
            parsed_path = urllib.parse.urlparse(self.path).path
            if parsed_path == "/":
                self.send_file("static/index.html", "text/html")
            elif parsed_path == "/api/status":
                self.send_json({
                    "status": "online",
                    "service": "LUMORA AI Backend Engine (StdLib)",
                    "rag_active": SESSION_DATA["rag_chain"] is not None
                })
            elif parsed_path.startswith("/static/"):
                filepath = parsed_path.lstrip("/")
                if os.path.exists(filepath):
                    mimetype = "text/css" if filepath.endswith(".css") else "application/javascript" if filepath.endswith(".js") else "text/html"
                    self.send_file(filepath, mimetype)
                else:
                    self.send_error(404, "File Not Found")
            else:
                self.send_error(404, "Not Found")

        def do_POST(self):
            content_length = int(self.headers.get('Content-Length', 0))
            post_data = self.rfile.read(content_length)
            body = json.loads(post_data.decode('utf-8')) if post_data else {}

            parsed_path = urllib.parse.urlparse(self.path).path

            if parsed_path == "/api/metadata":
                res, code = handle_metadata(body.get("url", ""))
                self.send_json(res, status_code=code)
            elif parsed_path == "/api/process":
                res, code = handle_process(body.get("source", ""), body.get("language", "english"))
                self.send_json(res, status_code=code)
            elif parsed_path == "/api/chat":
                res, code = handle_chat(body.get("question", ""))
                self.send_json(res, status_code=code)
            else:
                self.send_error(404, "API Endpoint Not Found")

        def send_file(self, filepath, mimetype):
            try:
                with open(filepath, 'rb') as f:
                    content = f.read()
                self.send_response(200)
                self.send_header('Content-Type', mimetype)
                self.send_header('Content-Length', str(len(content)))
                self.end_headers()
                self.wfile.write(content)
            except Exception as e:
                self.send_error(500, str(e))

        def send_json(self, data, status_code=200):
            content = json.dumps(data).encode('utf-8')
            self.send_response(status_code)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Content-Length', str(len(content)))
            self.end_headers()
            self.wfile.write(content)

    def start_server():
        PORT = 8000
        print(f"\n🚀 Starting LUMORA AI Web Server on http://localhost:{PORT} ...\n")
        with socketserver.TCPServer(("", PORT), LumoraHTTPRequestHandler) as httpd:
            httpd.serve_forever()

if __name__ == "__main__":
    start_server()
