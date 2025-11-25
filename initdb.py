#!/usr/bin/env python3
"""Script de Inicialização (Atividade 2): Carrega dados do JSON e CSV para o banco SQLite."""

import sqlite3
import json
import os

# Usar caminho absoluto para evitar problemas com diretório de trabalho
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
DATABASE_NAME = os.path.join(PROJECT_ROOT, "censoescolar.db")
JSON_FILE = os.path.join(PROJECT_ROOT, "data", "instituicoesensino.json")
SCHEMA_FILE = os.path.join(PROJECT_ROOT, "schema.sql")


def create_tables():
    """Cria as tabelas a partir de schema.sql."""
    print("Iniciando criação do banco de dados...")
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()

    with open('schema.sql') as f:
        print("Criando as tabelas...")
        conn.executescript(f.read())

    print("Inserindo usuário padrão...")
    cursor.execute("INSERT INTO tb_usuario (nome, cpf, nascimento) VALUES (?, ?, ?)",
                   ('João da Silva', '00011122255', '2025-10-30'))
    conn.commit()

    print("✓ Tabelas criadas com sucesso")
    return conn


def load_json_data(json_path):
    """Carrega dados do arquivo JSON."""
    if not os.path.exists(json_path):
        print(f"Arquivo JSON não encontrado: {json_path}")
        return []
    
    try:
        with open(json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        print(f"✓ JSON carregado: {len(data)} registros")
        return data
    except Exception as e:
        print(f"✗ Erro ao carregar JSON: {e}")
        return []


def insert_instituicoes(conn, data):
    """Insere instituições do JSON no banco de dados."""
    if not data:
        print("Nenhum dado para inserir.")
        return 0
    
    sql = '''INSERT OR IGNORE INTO tb_instituicao 
        (codigo, nome, co_uf, co_municipio, qt_mat_bas, qt_mat_prof, qt_mat_esp)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    '''
    
    try:
        cursor = conn.cursor()
        inserted = 0
        for row in data:
            cursor.execute(sql, (
                str(row.get('codigo', '')),
                str(row.get('nome', '')),
                int(row.get('co_uf', 0)),
                int(row.get('co_municipio', 0)),
                int(row.get('qt_mat_bas', 0)),
                int(row.get('qt_mat_prof', 0)),
                int(row.get('qt_mat_esp', 0)),
            ))
            if cursor.rowcount > 0:
                inserted += 1
        
        conn.commit()
        print(f"✓ {inserted} instituições do JSON inseridas com sucesso")
        return inserted
    except Exception as e:
        print(f"✗ Erro ao inserir dados: {e}")
        return 0


def check_existing_data(conn):
    """Verifica se já existem dados no banco."""
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM tb_instituicao")
        count = cursor.fetchone()[0]
        return count
    except Exception:
        return 0


def main():
    print("\n=== Inicialização do Banco de Dados (CensoEscolarAPI) ===\n")
    
    # Verificar se o banco já existe
    db_exists = os.path.exists(DATABASE_NAME)
    
    if db_exists:
        print(f"Banco de dados '{DATABASE_NAME}' já existe.")
        conn = sqlite3.connect(DATABASE_NAME)
        existing_count = check_existing_data(conn)
        
        if existing_count > 0:
            print(f"O banco já possui {existing_count} registros de instituições.")
            response = input("Deseja recarregar os dados do JSON? (s/n): ").strip().lower()
            if response != 's':
                print("Operação cancelada.")
                conn.close()
                return
            
            # Limpar tabela de instituições
            try:
                conn.execute("DELETE FROM tb_instituicao")
                conn.commit()
                print("✓ Dados existentes removidos")
            except Exception as e:
                print(f"✗ Erro ao limpar dados: {e}")
                conn.close()
                return
        else:
            # Tabelas existem mas estão vazias, criar usuário padrão se não existir
            try:
                cursor = conn.cursor()
                cursor.execute("SELECT COUNT(*) FROM tb_usuario")
                user_count = cursor.fetchone()[0]
                if user_count == 0:
                    cursor.execute("INSERT INTO tb_usuario (nome, cpf, nascimento) VALUES (?, ?, ?)",
                                   ('João da Silva', '00011122255', '2025-10-30'))
                    conn.commit()
                    print("✓ Usuário padrão inserido")
            except Exception as e:
                print(f"✗ Erro ao inserir usuário padrão: {e}")
    else:
        conn = create_tables()
    
    # Carregar JSON
    data = load_json_data(JSON_FILE)
    
    # Inserir dados
    if data:
        insert_instituicoes(conn, data)
    
    # Verificar resultado final
    final_count = check_existing_data(conn)
    print(f"\n✓ Inicialização concluída! Total de registros de instituições: {final_count}\n")
    
    conn.close()


if __name__ == "__main__":
    main()
