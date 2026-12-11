CodeAlpha FAQ Chatbot
Task 2 of the CodeAlpha Artificial Intelligence assignment. Ask a question in the chat or select one of the 13 FAQs. Answers cite the relevant section of the supplied internship guide.
Run locally
Use Python 3.10 or later. From this folder, run
python -m pip install -r requirements.txt
python app.py
Open http://127.0.0.1:3000 in your browser. To choose another port, run python app.py --port 3001. Stop the server with Ctrl+C. Once dependencies are installed, the app runs offline.
Run with Docker

```sh
docker build -t codealpha-chatbot .
docker run --rm --name codealpha-chatbot -p 127.0.0.1:3001:3000 codealpha-chatbot
```

Open http://127.0.0.1:3001 in your browser. The container listens on port 3000.

To use the prebuilt Linux image, open the latest successful [Docker build](https://github.com/chethaner/codealphachartbat/actions/workflows/docker.yml) and download the `codealpha-chatbot-image` artifact. Extract the ZIP, then run these commands from the extracted folder with Docker Desktop in Linux container mode.

```sh
docker load -i codealpha-chatbot.tar.gz
docker run --rm --name codealpha-chatbot -p 127.0.0.1:3001:3000 codealpha-chatbot
```

How matching works
The examples and answers in faqs.json are based on Artificial Intelligence Tasks & Instructions — CodeAlpha. At startup, scikit-learn lowercases, normalizes accents, tokenizes, filters stop words, and calculates TF-IDF weights for words and pairs of words. Each question is compared with the FAQ questions and example phrasings using cosine similarity. The highest-scoring example supplies the answer when its score reaches 0.32. Otherwise the chatbot asks for a more specific question. Each message is matched independently.

Try “Is one project enough?” or “Where is the submission form?” To extend coverage, edit the FAQ data and restart the server.
