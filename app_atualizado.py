
import os
import secrets
import hmac
import psycopg2
import requests
import hashlib
import base64
import time
from urllib.parse import urlencode
from datetime import timedelta
from flask import (
    Flask, jsonify, request, session,
    redirect, url_for, render_template_string
)

app = Flask(__name__)

ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD")
SECRET_KEY = os.environ.get("SECRET_KEY")

app.secret_key = SECRET_KEY

app.config.update(
    SESSION_COOKIE_SECURE=True,
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    PERMANENT_SESSION_LIFETIME=timedelta(hours=2)
)


@app.before_request
def proteger_sistema():
    if request.endpoint == "health":
        return

    if not all([ADMIN_USERNAME, ADMIN_PASSWORD, SECRET_KEY]):
        return "Configuracao de seguranca incompleta.", 503

    if request.endpoint == "login":
        return

    if not session.get("authenticated"):
        return redirect(url_for("login"))


@app.after_request
def seguranca_resposta(response):
    response.headers["Cache-Control"] = "no-store"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "no-referrer"
    return response


@app.route("/login", methods=["GET", "POST"])
def login():
    erro = ""

    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_urlsafe(32)

    if request.method == "POST":
        token = request.form.get("csrf_token", "")

        if not hmac.compare_digest(
            token.encode(), session["csrf_token"].encode()
        ):
            return "Solicitacao invalida.", 400

        usuario = request.form.get("usuario", "")
        senha = request.form.get("senha", "")

        usuario_ok = hmac.compare_digest(
            usuario.encode(), ADMIN_USERNAME.encode()
        )

        senha_ok = hmac.compare_digest(
            senha.encode(), ADMIN_PASSWORD.encode()
        )

        if usuario_ok and senha_ok:
            session.clear()
            session.permanent = True
            session["authenticated"] = True
            session["csrf_token"] = secrets.token_urlsafe(32)
            return redirect(url_for("home"))

        erro = "Usuário ou senha incorretos."

    return render_template_string("""
    <!DOCTYPE html>
    <html lang="pt-BR">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport"
              content="width=device-width, initial-scale=1">
        <title>Login | Armazém Natural</title>
        <style>
            * { box-sizing: border-box; }
            body {
                margin: 0;
                font-family: Arial, sans-serif;
                background: #173d2b;
                min-height: 100vh;
                display: flex;
                align-items: center;
                justify-content: center;
                padding: 20px;
            }
            .login-box {
                background: white;
                padding: 40px;
                border-radius: 16px;
                width: 100%;
                max-width: 420px;
                box-shadow: 0 10px 40px #0003;
            }
            h1 {
                color: #173d2b;
                font-size: 25px;
                text-align: center;
            }
            p {
                color: #627269;
                text-align: center;
            }
            label {
                display: block;
                margin-top: 20px;
                color: #24332b;
                font-weight: bold;
            }
            input {
                width: 100%;
                padding: 14px;
                margin-top: 8px;
                border: 1px solid #ccd5cf;
                border-radius: 7px;
                font-size: 16px;
            }
            button {
                width: 100%;
                margin-top: 25px;
                padding: 15px;
                background: #214b36;
                color: white;
                border: none;
                border-radius: 7px;
                font-size: 16px;
                cursor: pointer;
            }
            button:hover {
                background: #37684b;
            }
            .erro {
                color: #a32020;
                background: #fde8e8;
                padding: 12px;
                border-radius: 6px;
            }
            footer {
                text-align: center;
                color: #829087;
                margin-top: 25px;
                font-size: 12px;
            }
        </style>
    </head>
    <body>
        <div class="login-box">
            <h1>Armazém Natural em Grãos</h1>
            <p>Central de Gestão E-commerce</p>
            <hr>
            <p>Acesso administrativo restrito</p>

            {% if erro %}
                <div class="erro">{{ erro }}</div>
            {% endif %}

            <form method="POST">
                <input type="hidden" name="csrf_token"
                       value="{{ session.csrf_token }}">

                <label>Usuário</label>
                <input type="text" name="usuario"
                       autocomplete="username" required>

                <label>Senha</label>
                <input type="password" name="senha"
                       autocomplete="current-password" required>

                <button type="submit">Entrar no sistema</button>
            </form>

            <footer>
                Armazém Natural em Grãos<br>
                Sistema de gestão empresarial
            </footer>
        </div>
    </body>
    </html>
    """, erro=erro)


@app.route("/logout", methods=["POST"])
def logout():
    token = request.form.get("csrf_token", "")

    if not hmac.compare_digest(
        token.encode(), session.get("csrf_token", "").encode()
    ):
        return "Solicitacao invalida.", 400

    session.clear()
    return redirect(url_for("login"))


def testar_banco():
    url = os.environ.get("DATABASE_URL")

    if not url:
        return False

    conn = None

    try:
        conn = psycopg2.connect(url, connect_timeout=5)

        with conn.cursor() as cursor:
            cursor.execute("SELECT 1")
            return cursor.fetchone() == (1,)

    except psycopg2.Error:
        return False

    finally:
        if conn is not None:
            conn.close()


@app.route("/api/database/status")
def database_status():
    conectado = testar_banco()
    return jsonify(conectado=conectado), 200 if conectado else 503


@app.route("/")
def home():
    banco_conectado = testar_banco()
    ml_status = consultar_ml() if banco_conectado else "Banco indisponível"

    return render_template_string("""
    <!DOCTYPE html>
    <html lang="pt-BR">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport"
              content="width=device-width, initial-scale=1">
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
                display: flex;
                align-items: center;
                justify-content: space-between;
                flex-wrap: wrap;
                gap: 15px;
            }

            header h1 { margin: 0; }
            header p { color: #d0e5d8; }

            .logout {
                background: #ffffff20;
                color: white;
                padding: 12px 20px;
                border: 1px solid #ffffff60;
                border-radius: 6px;
                cursor: pointer;
            }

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
                min-width: 0;
            }

            .cards {
                display: grid;
                grid-template-columns:
                    repeat(auto-fit, minmax(200px, 1fr));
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

            .conectado {
                background: #e1f3e7;
                color: #214b36;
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
            <div>
                <h1>Armazém Natural em Grãos</h1>
                <p>Central de Gestão E-commerce</p>
            </div>

            <form action="/logout" method="POST">
                <input type="hidden" name="csrf_token"
                       value="{{ session.csrf_token }}">

                <button class="logout" type="submit">
                    Sair do sistema
                </button>
            </form>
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

                <div class="panel">
                    <h2>Banco de dados PostgreSQL</h2>

                    {% if banco_conectado %}

                    <div class="status conectado">
                        Banco de dados conectado.
                    </div>

                    {% else %}

                    <div class="status">
                        Banco de dados indisponível.
                        Verifique a configuração.
                    </div>

                    {% endif %}
                </div>

                <div class="panel" id="integracao">
                    <h2>Integração Mercado Livre</h2>

                    <div class="status">
                        {{ ml_status }}
                    </div>

                    <form method="POST" action="{{ url_for('ml_connect') }}">
                        <input type="hidden" name="csrf_token" value="{{ session.csrf_token }}">
                        <button type="submit">Conectar ao Mercado Livre</button>
                    </form>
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
    """, banco_conectado=banco_conectado, ml_status=ml_status)


@app.route("/health")
def health():
    return jsonify(status="online")


def ml_config():
    return [os.environ.get(k) for k in ("ML_CLIENT_ID", "ML_CLIENT_SECRET", "ML_REDIRECT_URI")]


def ml_token(data):
    client_id, client_secret, _ = ml_config()
    response = requests.post("https://api.mercadolibre.com/oauth/token",
        data=dict(data, client_id=client_id, client_secret=client_secret),
        timeout=15, allow_redirects=False)
    if response.status_code != 200:
        raise ValueError("Falha na autorização")
    token = response.json()
    if not token.get("access_token") or not token.get("refresh_token"):
        raise ValueError("Resposta sem tokens necessários")
    return token


def guardar_ml(cursor, token):
    cursor.execute("""INSERT INTO ml_oauth (id, access_token, refresh_token, expires_at, user_id)
        VALUES (1, %s, %s, NOW() + %s * INTERVAL '1 second', %s)
        ON CONFLICT (id) DO UPDATE SET access_token=EXCLUDED.access_token,
        refresh_token=EXCLUDED.refresh_token, expires_at=EXCLUDED.expires_at,
        user_id=EXCLUDED.user_id""", (token["access_token"], token["refresh_token"],
        int(token["expires_in"]), str(token["user_id"])))


@app.route("/oauth/connect", methods=["POST"])
def ml_connect():
    if not hmac.compare_digest(request.form.get("csrf_token", ""), session.get("csrf_token", "")):
        return "Solicitação inválida", 400
    if not all(ml_config()):
        return "Credenciais não configuradas", 503
    client_id, _, uri = ml_config()
    verifier = secrets.token_urlsafe(64)
    state = secrets.token_urlsafe(32)
    session["ml_state"] = state
    session["ml_verifier"] = verifier
    session["ml_started"] = time.time()
    challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).decode().rstrip("=")
    return redirect("https://auth.mercadolivre.com.br/authorization?" + urlencode({
        "response_type": "code", "client_id": client_id, "redirect_uri": uri,
        "state": state, "code_challenge": challenge, "code_challenge_method": "S256"}))


@app.route("/oauth/callback")
def callback():
    state = session.pop("ml_state", "")
    verifier = session.pop("ml_verifier", "")
    started = session.pop("ml_started", 0)
    if not state or not verifier or time.time() - started > 600 or not hmac.compare_digest(state, request.args.get("state", "")):
        return "Autorização inválida ou expirada. Retorne ao painel.", 400
    if request.args.get("error") or not request.args.get("code"):
        return "Autorização não concluída. Retorne ao painel.", 400
    conn = None
    try:
        token = ml_token({"grant_type": "authorization_code", "code": request.args["code"],
                          "redirect_uri": ml_config()[2], "code_verifier": verifier})
        conn = psycopg2.connect(os.environ["DATABASE_URL"], connect_timeout=5)
        with conn:
            with conn.cursor() as cursor:
                guardar_ml(cursor, token)
        return redirect(url_for("home"))
    except (requests.RequestException, psycopg2.Error, ValueError, KeyError):
        return "Não foi possível concluir a conexão. Retorne ao painel e tente novamente.", 502
    finally:
        if conn is not None:
            conn.close()


def consultar_ml():
    if not all(ml_config()):
        return "Credenciais não configuradas"
    conn = None
    try:
        conn = psycopg2.connect(os.environ["DATABASE_URL"], connect_timeout=5)
        with conn:
            with conn.cursor() as cursor:
                cursor.execute("SELECT access_token, refresh_token, expires_at <= NOW() + INTERVAL '2 minutes', user_id FROM ml_oauth WHERE id=1 FOR UPDATE")
                row = cursor.fetchone()
                if not row:
                    return "Aguardando conexão com Mercado Livre"
                access, refresh, expired, user_id = row
                if expired:
                    token = ml_token({"grant_type": "refresh_token", "refresh_token": refresh})
                    token.setdefault("user_id", user_id)
                    guardar_ml(cursor, token)
                    access = token["access_token"]
        response = requests.get("https://api.mercadolibre.com/users/me",
            headers={"Authorization": "Bearer " + access}, timeout=10, allow_redirects=False)
        if response.status_code == 200:
            return "Conectado: " + str(response.json().get("nickname", user_id))
        return "Conexão não confirmada. Verifique a autorização."
    except (requests.RequestException, psycopg2.Error, ValueError, KeyError):
        return "Não foi possível verificar a conexão. Tente novamente."
    finally:
        if conn is not None:
            conn.close()



def inicializar_banco():
    url = os.environ.get("DATABASE_URL")

    if not url:
        raise RuntimeError("DATABASE_URL nao configurada")

    conn = psycopg2.connect(url, connect_timeout=10)

    try:
        with conn:
            with conn.cursor() as cursor:

                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS ml_oauth (
                        id INTEGER PRIMARY KEY CHECK (id = 1),
                        access_token TEXT NOT NULL,
                        refresh_token TEXT NOT NULL,
                        expires_at TIMESTAMPTZ NOT NULL,
                        user_id TEXT NOT NULL
                    );

                    CREATE TABLE IF NOT EXISTS produtos (
                        id BIGSERIAL PRIMARY KEY,
                        sku VARCHAR(100) UNIQUE NOT NULL,
                        descricao TEXT NOT NULL,
                        ncm VARCHAR(8),
                        codigo_barras VARCHAR(50),
                        custo NUMERIC(14,2),
                        preco_venda NUMERIC(14,2),
                        ativo BOOLEAN DEFAULT TRUE,
                        criado_em TIMESTAMPTZ DEFAULT NOW()
                    );

                    CREATE TABLE IF NOT EXISTS anuncios (
                        id BIGSERIAL PRIMARY KEY,
                        produto_id BIGINT REFERENCES produtos(id),
                        codigo_ml VARCHAR(50) UNIQUE NOT NULL,
                        titulo TEXT,
                        preco NUMERIC(14,2),
                        quantidade INTEGER DEFAULT 0,
                        status VARCHAR(50),
                        atualizado_em TIMESTAMPTZ DEFAULT NOW()
                    );

                    CREATE TABLE IF NOT EXISTS vendas (
                        id BIGSERIAL PRIMARY KEY,
                        pedido_ml VARCHAR(100) UNIQUE NOT NULL,
                        data_venda TIMESTAMPTZ,
                        valor_total NUMERIC(14,2),
                        taxa_ml NUMERIC(14,2),
                        frete NUMERIC(14,2),
                        status VARCHAR(50)
                    );

                    CREATE TABLE IF NOT EXISTS itens_venda (
                        id BIGSERIAL PRIMARY KEY,
                        venda_id BIGINT NOT NULL REFERENCES vendas(id),
                        produto_id BIGINT REFERENCES produtos(id),
                        quantidade INTEGER NOT NULL,
                        valor_unitario NUMERIC(14,2),
                        custo_unitario NUMERIC(14,2)
                    );

                    CREATE TABLE IF NOT EXISTS estoque (
                        id BIGSERIAL PRIMARY KEY,
                        produto_id BIGINT NOT NULL REFERENCES produtos(id),
                        quantidade INTEGER DEFAULT 0,
                        estoque_minimo INTEGER DEFAULT 0,
                        atualizado_em TIMESTAMPTZ DEFAULT NOW(),
                        UNIQUE(produto_id)
                    );

                    CREATE TABLE IF NOT EXISTS estoque_full (
                        id BIGSERIAL PRIMARY KEY,
                        produto_id BIGINT NOT NULL REFERENCES produtos(id),
                        codigo_inventario VARCHAR(100) UNIQUE,
                        quantidade_disponivel INTEGER DEFAULT 0,
                        quantidade_reservada INTEGER DEFAULT 0,
                        quantidade_intransito INTEGER DEFAULT 0,
                        atualizado_em TIMESTAMPTZ DEFAULT NOW()
                    );

                    CREATE TABLE IF NOT EXISTS movimentacoes (
                        id BIGSERIAL PRIMARY KEY,
                        produto_id BIGINT REFERENCES produtos(id),
                        tipo VARCHAR(50),
                        quantidade INTEGER NOT NULL,
                        origem VARCHAR(100),
                        observacao TEXT,
                        criado_em TIMESTAMPTZ DEFAULT NOW()
                    );

                    CREATE TABLE IF NOT EXISTS financeiro (
                        id BIGSERIAL PRIMARY KEY,
                        venda_id BIGINT REFERENCES vendas(id),
                        tipo VARCHAR(50),
                        categoria VARCHAR(100),
                        descricao TEXT,
                        valor NUMERIC(14,2) NOT NULL,
                        data_lancamento TIMESTAMPTZ DEFAULT NOW()
                    );

                    CREATE TABLE IF NOT EXISTS integracoes (
                        id BIGSERIAL PRIMARY KEY,
                        plataforma VARCHAR(100) UNIQUE NOT NULL,
                        status VARCHAR(50),
                        ultima_sincronizacao TIMESTAMPTZ
                    );

                    CREATE TABLE IF NOT EXISTS logs (
                        id BIGSERIAL PRIMARY KEY,
                        operacao VARCHAR(100),
                        descricao TEXT,
                        criado_em TIMESTAMPTZ DEFAULT NOW()
                    );
                """)

    finally:
        conn.close()


@app.cli.command("init-db")
def init_db_command():
    inicializar_banco()
    print("Banco de dados inicializado com sucesso.")
inicializar_banco()