"""Flask API server for RAG query UI."""

import asyncio
import os
from flask import Flask, request, jsonify, send_from_directory
from dotenv import load_dotenv

from src.rag.chroma_client import ChromaRAGClient
from src.workflows.rag_workflow import RAGWorkflow

load_dotenv()

app = Flask(__name__, static_folder="static", static_url_path="")
rag_client = ChromaRAGClient()
workflow = RAGWorkflow(rag_client=rag_client)


@app.route("/")
def index():
    return send_from_directory("static", "index.html")


@app.route("/api/query", methods=["POST"])
def query():
    data = request.get_json() or {}
    user_query = (data.get("query") or "").strip()
    if not user_query:
        return jsonify({"error": "Missing or empty 'query'"}), 400
    try:
        result = asyncio.run(workflow.arun(user_query))
        return jsonify({
            "query": result.get("query", user_query),
            "response": result.get("response", ""),
            "retrieved_context": result.get("retrieved_context", []),
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
