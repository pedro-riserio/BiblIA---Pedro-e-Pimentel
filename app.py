from flask import Flask, request, jsonify, render_template, redirect, url_for, session
import google.generativeai as genai
import json
import os
import functools
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv

# Carrega variáveis de ambiente do arquivo .env se existir
load_dotenv()

app = Flask(__name__)
# Usa variável de ambiente para a chave secreta ou um valor padrão
app.secret_key = os.environ.get("SECRET_KEY", "segredo_super_seguro")

# Configuração da API Gemini
API_KEY = os.environ.get("GEMINI_API_KEY", "AIzaSyBRbLtqr6q0bb8u8_Jxwk0gkiqkXlFyzKo")
genai.configure(api_key=API_KEY)
model = genai.GenerativeModel("gemini-2.0-flash")

# Caminho do arquivo de usuários
def get_usuarios_path():
    return app.config.get('USUARIOS_PATH', 'usuarios.json')

# Funções auxiliares para JSON
def carregar_usuarios():
    usuarios_path = get_usuarios_path()
    if os.path.exists(usuarios_path):
        with open(usuarios_path, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def salvar_usuarios(usuarios):
    usuarios_path = get_usuarios_path()
    with open(usuarios_path, "w", encoding="utf-8") as f:
        json.dump(usuarios, f, indent=4, ensure_ascii=False)

# Decorator para verificar se o usuário está logado
def login_required(f):
    @functools.wraps(f)
    def decorated_function(*args, **kwargs):
        if "email" not in session:
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated_function

# Rotas principais
@app.route("/")
@login_required
def index():
    nome_usuario = session.get("nome")
    return render_template("index.html", usuario=nome_usuario)

@app.route("/login")
def login():
    # Se o usuário já estiver logado, redireciona para a página principal
    if "email" in session:
        return redirect(url_for("index"))
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/cadastro")
def cadastro():
    # Se o usuário já estiver logado, redireciona para a página principal
    if "email" in session:
        return redirect(url_for("index"))
    return render_template("cadastro.html")

# Rota para cadastrar usuários
@app.route("/cadastrar", methods=["POST"])
def cadastrar():
    dados = request.get_json()
    usuarios = carregar_usuarios()

    if not all([dados.get("nome"), dados.get("email"), dados.get("senha")]):
        return jsonify({"sucesso": False, "mensagem": "Todos os campos são obrigatórios!"})

    if any(u["email"] == dados["email"] for u in usuarios):
        return jsonify({"sucesso": False, "mensagem": "Email já cadastrado!"})

    novo_usuario = {
        "nome": dados["nome"],
        "email": dados["email"],
        "senha": generate_password_hash(dados["senha"]),
        "perguntas": []
    }

    usuarios.append(novo_usuario)
    salvar_usuarios(usuarios)

    # Mantém sessão ativa após cadastro
    session["nome"] = dados["nome"]
    session["email"] = dados["email"]
    session["historico"] = []

    return jsonify({
        "sucesso": True,
        "mensagem": "Cadastro realizado com sucesso!",
        "redirect": "/"
    })

# Rota para fazer login
@app.route("/login", methods=["POST"])
def fazer_login():
    dados = request.get_json()
    usuarios = carregar_usuarios()

    if not all([dados.get("email"), dados.get("senha")]):
        return jsonify({"sucesso": False, "mensagem": "Email e senha são obrigatórios!"})

    for usuario in usuarios:
        if usuario["email"] == dados["email"] and check_password_hash(usuario["senha"], dados["senha"]):
            # Mantém sessão ativa após login
            session["nome"] = usuario["nome"]
            session["email"] = usuario["email"]
            session["historico"] = []
            return jsonify({
                "sucesso": True,
                "mensagem": "Login realizado com sucesso!",
                "redirect": "/"
            })

    return jsonify({"sucesso": False, "mensagem": "Email ou senha incorretos!"})

# Rota para fazer pergunta à IA com contexto
@app.route("/perguntar", methods=["POST"])
@login_required
def perguntar():
    dados = request.get_json()
    pergunta = dados["pergunta"]

    # Carrega o histórico da sessão ou inicializa se não existir
    if "historico" not in session:
        session["historico"] = []
    
    # Adiciona a nova pergunta ao histórico
    session["historico"].append({"tipo": "pergunta", "conteudo": pergunta})

    # Pega os últimos 5 itens do histórico (perguntas e respostas)
    historico = session["historico"][-5:]

    # Formata o histórico para incluir no prompt
    contexto_formatado = []
    for item in historico:
        if item["tipo"] == "pergunta":
            contexto_formatado.append(f"Usuário: {item['conteudo']}")
        else:
            contexto_formatado.append(f"IA: {item['conteudo']}")

    contexto = "\n".join(contexto_formatado)

    prompt = (
        "Você é uma IA bíblica. Responda com base nas Escrituras. "
        "Seja clara, direta e organizada. Use parágrafos para facilitar a leitura.\n\n"
        "Histórico recente da conversa (perguntas e respostas):\n"
        f"{contexto}\n\n"
        f"Pergunta atual: {pergunta}\n\n"
        "Considere o histórico acima para responder de forma contextualizada."
    )

    try:
        resposta = model.generate_content(prompt).text
    except Exception as e:
        return jsonify({"resposta": f"Erro ao processar a pergunta: {str(e)}"})

    # Adiciona a resposta ao histórico da sessão
    session["historico"].append({"tipo": "resposta", "conteudo": resposta})
    session.modified = True  # Garante que a sessão será salva

    # Salva no JSON se usuário estiver logado
    email = session.get("email")
    if email:
        usuarios = carregar_usuarios()
        for usuario in usuarios:
            if usuario["email"] == email:
                usuario["perguntas"].append({
                    "pergunta": pergunta,
                    "resposta": resposta
                })
                salvar_usuarios(usuarios)
                break

    return jsonify({"resposta": resposta})

if __name__ == "__main__":
    usuarios_path = get_usuarios_path()
    if not os.path.exists(usuarios_path):
        with open(usuarios_path, "w", encoding="utf-8") as f:
            json.dump([], f)

    # Configuração para permitir que a aplicação seja acessada externamente
    # Obtém a porta do ambiente (para plataformas como Heroku) ou usa 5000 como padrão
    port = int(os.environ.get("PORT", 5000))
    # Em produção, debug deve ser False
    debug = os.environ.get("FLASK_ENV", "production") == "development"
    app.run(host='0.0.0.0', port=port, debug=debug)
    