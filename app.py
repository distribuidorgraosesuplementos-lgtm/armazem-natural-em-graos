
from flask import Flask, jsonify

app = Flask(__name__)

@app.route("/")
def home():
    return """
    <!DOCTYPE html>
    <html lang="pt-BR">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <title>Armazém Natural | Gestão</title>
        <style>
            * { box-sizing: border-box; }
            body {
                margin: 0;
                font-family: Arial, sans-serif;
                background: #f4f6f8;
                color: #24332b;
            }
            header {
                background: #173d2b;
                color: white;
                padding: 25px;
            }
            header h1 { margin: 0; }
            header p { color: #d0e5d8; }
            .layout {
                display: flex;
                min-height: 85vh;
            }
            nav {
                width: 240px;
                background: #214b36;
                padding: 20px;
                color: white;
            }
            nav a {
                display: block;
                padding: 15px 10px;
                color: white;
                text-decoration: none;
                border-bottom: 1px solid #41634e;
            }
            nav a:hover {
                background: #37684b;
            }
            main {
                flex: 1;
                padding: 30px;
            }
            .cards {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
                gap: 20px;
            }
            .card {
                background: white;
                padding: 24px;
                border-radius: 10px;
                border: 1px solid #e0e5e2;
            }
            .card h3 {
                font-size: 15px;
                color: #627269;
            }
            .card strong {
                font-size: 28px;
                color: #214b36;
            }
            .panel {
                background: white;
                margin-top: 25px;
                padding: 25px;
                border-radius: 10px;
            }
            .status {
                background: #fff3cd;
                padding: 15px;
                border-radius: 6px;
                color: #795b12;
            }
            @media (max-width: 700px) {
                .layout { flex-direction: column; }
                nav { width: 100%; }
                main { padding: 15px; }
            }
        </style>
    </head>
    <body>
        <header>
            <h1>Armazém Natural em Grãos</h1>
            <p>Central de Gestão E-commerce</p>
        </header>

        <div class="layout">
            <nav>
                <h3>MENU PRINCIPAL</h3>
                <a href="#dashboard">Dashboard</a>
                <a href="#vendas">Vendas e Pedidos</a>
                <a href="#produtos">Produtos e Anúncios</a>
                <a href="#estoque">Controle de Estoque</a>
                <a href="#full">Mercado Livre Full</a>
                <a href="#financeiro">Financeiro</a>
                <a href="#relatorios">Relatórios</a>
                <a href="#integracao">Integrações</a>
            </nav>

            <main>
                <h2 id="dashboard">Visão Geral</h2>
                <p>Painel administrativo da empresa</p>

                <div class="cards">
                    <div class="card" id="vendas">
                        <h3>Vendas</h3>
                        <strong>--</strong>
                    </div>
                    <div class="card" id="financeiro">
                        <h3>Faturamento</h3>
                        <strong>R$ --</strong>
                    </div>
                    <div class="card" id="produtos">
                        <h3>Anúncios ativos</h3>
                        <strong>--</strong>
                    </div>
                    <div class="card" id="estoque">
                        <h3>Produtos em estoque</h3>
                        <strong>--</strong>
                    </div>
                    <div class="card" id="full">
                        <h3>Estoque Full</h3>
                        <strong>--</strong>
                    </div>
                    <div class="card">
                        <h3>Lucro líquido</h3>
                        <strong>R$ --</strong>
                    </div>
                </div>

                <div class="panel" id="integracao">
                    <h2>Integração Mercado Livre</h2>
                    <div class="status">
                        Aguardando configuração da autenticação.
                    </div>
                    <p>Os indicadores serão disponibilizados
                    após a integração com a API.</p>
                </div>

                <div class="panel" id="relatorios">
                    <h2>Relatórios gerenciais</h2>
                    <p>Aguardando sincronização dos dados.</p>
                </div>
            </main>
        </div>
    </body>
    </html>
    """

@app.route("/health")
def health():
    return jsonify(status="online")

@app.route("/oauth/callback")
def callback():
    return "Autenticacao ainda nao configurada.", 503
