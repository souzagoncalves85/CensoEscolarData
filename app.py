from flask import Flask, request, jsonify

from models.Usuario import Usuario
from helpers.database import get_all_users, get_user_by_id, get_all_instituicoes, get_instituicao_by_id
import sqlite3

app = Flask(__name__)

# Observação: os endpoints GET abaixo agora consultam o banco SQLite via
# helpers.database (censoescolar.db). Os endpoints POST ainda usam a lista
# em memória (para demo) — pode-se estender para inserir no DB se desejar.

# lista em memória usada pelo POST exemplo (mantida para compatibilidade)
usuario = Usuario(1, "João", "00011122233", "2025-10-09")
usuarios = [usuario]


@app.get("/")
def index():
    return '{"versao":"2.0.0"}', 200


@app.get("/usuarios")
def getUsuarios():
    # Buscar todos os usuários do banco SQLite
    try:
        usuarios_db = get_all_users()
        return jsonify(usuarios_db), 200
    except Exception as e:
        return {"error": str(e)}, 500


@app.get("/usuarios/<int:id>")
def getUsuariosById(id: int):
    # Buscar usuário por id no DB
    user = get_user_by_id(id)
    if not user:
        return {"error": "Usuário não encontrado"}, 404
    return jsonify(user), 200


@app.post("/usuarios")
def setUsuarios():
    data = request.get_json()

    usuario = {"nome": data['nome']}
    usuarios.append(usuario)

    return usuario, 201


@app.get("/instituicoesensino")
def getInstituicoesEnsino():
    # Buscar instituições com paginação via query params ?page=1&per_page=50
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 50, type=int)

        # validações simples
        if page < 1:
            page = 1
        if per_page < 1 or per_page > 1000:
            per_page = 50

        offset = (page - 1) * per_page

        result = get_all_instituicoes(limit=per_page, offset=offset)
        return jsonify(result), 200
    except Exception as e:
        return {"error": str(e)}, 500


@app.get("/instituicoesensino/<int:id>")
def getInstituicoesEnsinoById(id: int):
    ie = get_instituicao_by_id(id)
    if not ie:
        return {"error": "Instituição não encontrada"}, 404
    return jsonify(ie), 200


if __name__ == "__main__":
    app.run(debug=True)
