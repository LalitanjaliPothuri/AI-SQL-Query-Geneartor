from flask import Flask
from flask import render_template
from flask import request
from flask import jsonify

from services.sql_generator import generate_sql
from services.query_executor import execute_sql

app = Flask(__name__)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/generate", methods=["POST"])
def generate():
    payload = request.get_json(silent=True) or {}
    question = payload.get("question", "").strip()

    if not question:
        return jsonify({
            "sql": "",
            "result": {"error": "Please provide a natural language question."}
        }), 400

    sql = generate_sql(question)
    result = execute_sql(sql)

    return jsonify({
        "sql": sql,
        "result": result
    })

@app.route("/api/generate", methods=["POST"])
def api_generate():
    return generate()

@app.route("/api/pipeline", methods=["POST"])
def api_pipeline():
    payload = request.get_json(silent=True) or {}
    question = payload.get("question", "").strip()

    if not question:
        return jsonify({
            "sql": "",
            "result": {"error": "Please provide a natural language question."}
        }), 400

    sql = generate_sql(question)
    result = execute_sql(sql)

    return jsonify({
        "sql": sql,
        "result": result
    })

@app.route("/api/execute", methods=["POST"])
def api_execute():
    payload = request.get_json(silent=True) or {}
    sql = payload.get("sql", "").strip()
    if not sql:
        return jsonify({"error": "Please provide SQL to execute."}), 400

    result = execute_sql(sql)
    return jsonify({"sql": sql, "result": result})

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0")