import sqlite3
import os
from typing import List, Dict, Optional, Any

# Usar caminho absoluto para evitar problemas com diretório de trabalho
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATABASE_NAME = os.path.join(PROJECT_ROOT, "censoescolar.db")


def get_connection():
	"""Cria e retorna uma conexão com row_factory configurado para dict-like rows."""
	conn = sqlite3.connect(DATABASE_NAME)
	conn.row_factory = sqlite3.Row
	return conn


# ==================== USUÁRIOS ====================

def get_all_users() -> List[Dict]:
	conn = get_connection()
	cur = conn.cursor()
	cur.execute("SELECT id, nome, cpf, nascimento FROM tb_usuario")
	rows = cur.fetchall()
	conn.close()

	return [dict(row) for row in rows]


def get_user_by_id(user_id: int) -> Optional[Dict]:
	conn = get_connection()
	cur = conn.cursor()
	cur.execute("SELECT id, nome, cpf, nascimento FROM tb_usuario WHERE id = ?", (user_id,))
	row = cur.fetchone()
	conn.close()
	return dict(row) if row else None


def create_user(nome: str, cpf: str = "", nascimento: str = "") -> Dict:
	"""Cria um novo usuário no banco de dados."""
	conn = get_connection()
	cur = conn.cursor()
	
	cur.execute(
		"INSERT INTO tb_usuario (nome, cpf, nascimento) VALUES (?, ?, ?)",
		(nome, cpf, nascimento)
	)
	conn.commit()
	
	user_id = cur.lastrowid
	conn.close()
	
	return get_user_by_id(user_id)


# ==================== INSTITUIÇÕES ====================

def get_all_instituicoes(limit: int = 50, offset: int = 0) -> Dict[str, Any]:
	"""Retorna instituições com paginação.

	Args:
		limit: número de registros por página
		offset: deslocamento (offset = (page-1)*limit)

	Retorna:
		dict com chaves: data (lista de registros), total, limit, offset, page, total_pages
	"""
	conn = get_connection()
	cur = conn.cursor()

	# total de registros
	cur.execute("SELECT COUNT(*) as total FROM tb_instituicao")
	total_row = cur.fetchone()
	total = int(total_row['total']) if total_row and 'total' in total_row.keys() else 0

	# buscar registros paginados
	cur.execute(
		"SELECT id, codigo, nome, co_uf, co_municipio, qt_mat_bas, qt_mat_prof, qt_mat_esp "
		"FROM tb_instituicao "
		"ORDER BY id ASC "
		"LIMIT ? OFFSET ?",
		(limit, offset)
	)
	rows = cur.fetchall()
	data = [dict(row) for row in rows]
	conn.close()

	page = (offset // limit) + 1 if limit > 0 else 1
	total_pages = (total + limit - 1) // limit if limit > 0 else 1

	return {
		'data': data,
		'total': total,
		'limit': limit,
		'offset': offset,
		'page': page,
		'total_pages': total_pages,
	}


def get_instituicao_by_id(inst_id: int) -> Optional[Dict]:
	conn = get_connection()
	cur = conn.cursor()
	cur.execute("SELECT id, codigo, nome, co_uf, co_municipio, qt_mat_bas, qt_mat_prof, qt_mat_esp FROM tb_instituicao WHERE id = ?", (inst_id,))
	row = cur.fetchone()
	conn.close()
	return dict(row) if row else None


def create_instituicao(codigo: str, nome: str, co_uf: int = 0, co_municipio: int = 0,
					   qt_mat_bas: int = 0, qt_mat_prof: int = 0, qt_mat_esp: int = 0) -> Dict:
	"""Cria uma nova instituição de ensino no banco de dados."""
	conn = get_connection()
	cur = conn.cursor()
	
	cur.execute(
		"INSERT INTO tb_instituicao (codigo, nome, co_uf, co_municipio, qt_mat_bas, qt_mat_prof, qt_mat_esp) "
		"VALUES (?, ?, ?, ?, ?, ?, ?)",
		(str(codigo), str(nome), int(co_uf), int(co_municipio), int(qt_mat_bas), int(qt_mat_prof), int(qt_mat_esp))
	)
	conn.commit()
	
	inst_id = cur.lastrowid
	conn.close()
	
	return get_instituicao_by_id(inst_id)


def update_instituicao(inst_id: int, data: Dict) -> Dict:
	"""Atualiza uma instituição de ensino."""
	conn = get_connection()
	cur = conn.cursor()
	
	# Construir SQL dinamicamente baseado em quais campos foram fornecidos
	fields = []
	values = []
	
	for field in ['codigo', 'nome', 'co_uf', 'co_municipio', 'qt_mat_bas', 'qt_mat_prof', 'qt_mat_esp']:
		if field in data:
			fields.append(f"{field} = ?")
			if field in ['co_uf', 'co_municipio', 'qt_mat_bas', 'qt_mat_prof', 'qt_mat_esp']:
				values.append(int(data[field]))
			else:
				values.append(str(data[field]))
	
	if not fields:
		conn.close()
		return get_instituicao_by_id(inst_id)
	
	values.append(inst_id)
	sql = f"UPDATE tb_instituicao SET {', '.join(fields)} WHERE id = ?"
	
	cur.execute(sql, values)
	conn.commit()
	conn.close()
	
	return get_instituicao_by_id(inst_id)


def delete_instituicao(inst_id: int) -> bool:
	"""Deleta uma instituição de ensino."""
	conn = get_connection()
	cur = conn.cursor()
	
	cur.execute("DELETE FROM tb_instituicao WHERE id = ?", (inst_id,))
	conn.commit()
	
	deleted = cur.rowcount > 0
	conn.close()
	
	return deleted
