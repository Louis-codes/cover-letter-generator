from flask import Flask, request, jsonify
from flask_cors import CORS
from automation import automation

app = Flask(__name__)
CORS(app)


@app.route('/generate', methods=['POST'])
def submit():
    data = request.json

    position_description = data.get("job_description", "")
    language = data.get("language", "")
    llm_provider = data.get("model", "")

    automation(position_description, llm_provider, language)

    return jsonify({"status": "ok"})


if __name__ == '__main__':
    app.run(port=5000, debug=True)
