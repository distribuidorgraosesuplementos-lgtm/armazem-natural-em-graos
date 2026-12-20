from flask import Flask, jsonify

app = Flask(__name__)

@app.route("/")
def home():
    return """
    <h1>Armazém Natural em Grãos</h1>
    <h2>Gestão E-commerce</h2>
    <p>Sistema de gestão integrado ao Mercado Livre.</p>
    <p>Status: integração em desenvolvimento.</p>
    """

@app.route("/health")
def health():
    return jsonify(status="online")

@app.route("/oauth/callback")
def callback():
    return "Autenticacao ainda nao configurada.", 503
