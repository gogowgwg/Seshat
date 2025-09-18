from flask import Flask, render_template, request, jsonify
from knowledge import get_answer  # نستورد الفنكشن من knowledge.py

app = Flask(__name__)

@app.route("/")
def home():
    return render_template("index.html")  # يفتح صفحة index.html من فولدر templates

@app.route("/ask", methods=["POST"])
def ask():
    data = request.get_json()
    question = data.get("question", "")
    answer = get_answer(question)
    return jsonify({"answer": answer})

if __name__ == "__main__":
    app.run(debug=True)