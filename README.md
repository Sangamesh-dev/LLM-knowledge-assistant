# 🧠 LLM Knowledge Assistant

> Drop in any text. Ask anything. Get instant answers.

A web app that turns any document into a queryable knowledge base — powered by Groq and LLaMA 3.1.

## 💡 The Idea
Ever wished you could just *ask* a document a question instead 
of reading the whole thing? That's exactly what this does.

## 🚀 How it Works
1. Upload any `.txt` or `.pdf` file
2. Ask it anything in the chat
3. Get a grounded, context-aware answer instantly
4. Follow-up questions work too — it remembers the conversation

## ⚡ Quickstart

pip install -r requirements.txt

Add your Groq API key to a `.env` file:
```
GROQ_API_KEY=your_key_here
```

Then run:
```
python app.py
```
Open `http://localhost:5000` in your browser.

## 🛠 Tech Stack
- Python + Flask
- Groq API — blazing fast inference
- LLaMA 3.1 8b Instant
- Vanilla HTML/CSS/JS frontend

## 🔮 What's Next
- [ ] Multi-document support
- [ ] Deploy online
- [ ] Conversation export