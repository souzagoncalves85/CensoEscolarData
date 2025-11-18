#!/usr/bin/env python3
"""CensoEscolarAPI - API Flask que manipula dados via SQLite."""

from flask import Flask, request, jsonify
from models.Usuario import Usuario
from helpers.database import (
    get_all_users, get_user_by_id, create_user,
    get_all_instituicoes, get_instituicao_by_id, 
    create_instituicao, update_instituicao, delete_instituicao
)
import sqlite3

app = Flask(__name__)
app.json.sort_keys = False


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
    """Criar novo usuário no banco de dados."""
    try:
        data = request.get_json()
        
        if not data or 'nome' not in data:
            return {"error": "Campo 'nome' é obrigatório"}, 400
        
        usuario = create_user(
            nome=data.get('nome'),
            cpf=data.get('cpf', ''),
            nascimento=data.get('nascimento', '')
        )
        return jsonify(usuario), 201
    except Exception as e:
        return {"error": str(e)}, 500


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


@app.post("/instituicoesensino")
def createInstituicao():
    """Criar nova instituição de ensino."""
    try:
        data = request.get_json()
        
        if not data or 'codigo' not in data or 'nome' not in data:
            return {"error": "Campos 'codigo' e 'nome' são obrigatórios"}, 400
        
        instituicao = create_instituicao(
            codigo=data.get('codigo'),
            nome=data.get('nome'),
            co_uf=data.get('co_uf', 0),
            co_municipio=data.get('co_municipio', 0),
            qt_mat_bas=data.get('qt_mat_bas', 0),
            qt_mat_prof=data.get('qt_mat_prof', 0),
            qt_mat_esp=data.get('qt_mat_esp', 0)
        )
        return jsonify(instituicao), 201
    except Exception as e:
        return {"error": str(e)}, 500


@app.put("/instituicoesensino/<int:id>")
def updateInstituicaoEnsino(id: int):
    """Atualizar instituição de ensino."""
    try:
        ie = get_instituicao_by_id(id)
        if not ie:
            return {"error": "Instituição não encontrada"}, 404
        
        data = request.get_json()
        instituicao = update_instituicao(id, data)
        return jsonify(instituicao), 200
    except Exception as e:
        return {"error": str(e)}, 500


@app.delete("/instituicoesensino/<int:id>")
def deleteInstituicaoEnsino(id: int):
    """Deletar instituição de ensino."""
    try:
        ie = get_instituicao_by_id(id)
        if not ie:
            return {"error": "Instituição não encontrada"}, 404
        
        delete_instituicao(id)
        return {"message": "Instituição deletada com sucesso"}, 204
    except Exception as e:
        return {"error": str(e)}, 500


if __name__ == "__main__":
    app.run(debug=True)
