"""Run the CodeAlpha FAQ chatbot with python app.py."""
import argparse
import json
import re
from difflib import get_close_matches
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

try:
    from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS, TfidfVectorizer
    from sklearn.metrics.pairwise import linear_kernel
except ImportError:
    from faq_matching import build_scorer
else:
    def build_scorer(documents):
        stop_words = sorted(ENGLISH_STOP_WORDS - {"one", "two", "three", "four", "many", "where", "when"})
        encoder = TfidfVectorizer(strip_accents="unicode", stop_words=stop_words,
                                  token_pattern=r"(?u)\b\w+\b", ngram_range=(1, 2))
        matrix = encoder.fit_transform(documents)
        return lambda question: linear_kernel(encoder.transform([question]), matrix)[0]

ROOT = Path(__file__).resolve().parent
FAQS = json.loads((ROOT / "faqs.json").read_text(encoding="utf-8"))
examples = [(text, index) for index, faq in enumerate(FAQS)
            for text in [faq["question"], *faq["phrases"]]]
score_question = build_scorer([text for text, _ in examples])
example_questions = {" ".join(re.findall(r"\w+", text.casefold())): index
                     for text, index in examples}
QUICK_REPLIES = {
    "hi": "Hi! What would you like to know about the CodeAlpha internship?",
    "hello": "Hello! Ask me about AI projects, submissions, or the internship certificate.",
    "hey": "Hey! How can I help with your internship?",
    "good morning": "Good morning! How can I help with your internship?",
    "good afternoon": "Good afternoon! How can I help with your internship?",
    "good evening": "Good evening! How can I help with your internship?",
    "how are you": "I'm ready to help. What would you like to know about the internship?",
    "thanks": "You're welcome!",
    "thank you": "You're welcome!",
    "bye": "Goodbye, and good luck with your internship!",
    "help": "Ask me which AI projects you can choose, how to submit your work, or how to earn your certificate.",
}


def answer(question):
    normalized = " ".join(re.findall(r"\w+", question.casefold()))
    if normalized in QUICK_REPLIES:
        return {"answer": QUICK_REPLIES[normalized], "section": None}

    scores = score_question(question)
    best = max(range(len(scores)), key=scores.__getitem__)
    if scores[best] >= 0.32:
        faq = FAQS[examples[best][1]]
    else:
        matches = get_close_matches(normalized, example_questions, n=1, cutoff=0.85)
        if not matches:
            if scores[best] >= 0.15:
                suggestion = FAQS[examples[best][1]]["question"]
                return {"answer": f"Did you mean “{suggestion}”?", "section": None}
            return {
                "answer": "I can help with the CodeAlpha internship. Ask me which AI projects you can choose, where to submit your work, or how to earn your certificate.",
                "section": None,
            }
        faq = FAQS[example_questions[matches[0]]]
    return {key: faq[key] for key in ("answer", "section")}


class Handler(BaseHTTPRequestHandler):
    def respond(self, status, data, mime="application/json; charset=utf-8"):
        payload = data if isinstance(data, bytes) else json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self):
        path = self.path.partition("?")[0]
        if path == "/api/questions":
            self.respond(200, [faq["question"] for faq in FAQS])
        elif path == "/":
            self.respond(200, (ROOT / "web/index.html").read_bytes(), "text/html; charset=utf-8")
        else:
            self.respond(404, {"error": "Page not found."})

    def do_POST(self):
        if self.path != "/api/chat":
            return self.respond(404, {"error": "Page not found."})
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 16384:
                raise ValueError
            message = json.loads(self.rfile.read(size))["question"]
            if not isinstance(message, str) or not 0 < len(message.strip()) <= 1000:
                raise ValueError
        except (ValueError, TypeError, KeyError):
            return self.respond(400, {"error": "Enter a question of 1 to 1,000 characters."})
        self.respond(200, answer(message))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=3000)
    args = parser.parse_args()
    print(f"FAQ chatbot listening at http://{args.host}:{args.port}", flush=True)
    ThreadingHTTPServer((args.host, args.port), Handler).serve_forever()
