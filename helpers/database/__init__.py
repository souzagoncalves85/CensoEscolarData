import sqlite3
from typing import List, Dict, Optional, Any

DATABASE_NAME = "censoescolar.db"


def get_connection():
	"""Cria e retorna uma conexão com row_factory configurado para dict-like rows."""
	conn = sqlite3.connect(DATABASE_NAME)
	conn.row_factory = sqlite3.Row
	return conn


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
