#!/usr/bin/env python3
"""Migração: importa linhas dos estados do Nordeste do CSV para `tb_instituicao` em censoescolar.db

Uso: python transferencia.py --csv microdados_ed_basica_2024.csv --db censoescolar.db
Opções: --batch-size, --dry-run, --replace
"""
import argparse
import csv
import os
import sqlite3
import sys

NORDESTE_UFS = {"MA", "PI", "CE", "RN", "PB", "PE", "AL", "SE", "BA"}


def parse_args():
    p = argparse.ArgumentParser(description="Migrar dados Nordeste para censoescolar.db")
    p.add_argument("--csv", default="microdados_ed_basica_2024.csv", help="Caminho para o CSV (delimitador ';')")
    p.add_argument("--db", default="censoescolar.db", help="Caminho para o arquivo SQLite")
    p.add_argument("--batch-size", type=int, default=1000, help="Tamanho do lote para inserções")
    p.add_argument("--dry-run", action="store_true", help="Não grava no banco; apenas conta o que seria inserido")
    p.add_argument("--replace", action="store_true", help="Apaga dados da tabela alvo antes de inserir")
    return p.parse_args()


def ensure_schema(conn):
    """Garante que a tabela tb_instituicao exista. Tenta ler `schema.sql` se disponível."""
    cur = conn.cursor()
    try:
        schema_path = os.path.join(os.path.dirname(__file__), 'schema.sql')
        if os.path.exists(schema_path):
            with open(schema_path, 'r', encoding='utf-8') as f:
                sql = f.read()
            cur.executescript(sql)
        else:
            # fallback: criar a tabela mínima necessária
            cur.execute('''
            CREATE TABLE IF NOT EXISTS tb_instituicao (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                codigo TEXT NOT NULL,
                nome TEXT NOT NULL,
                co_uf INTEGER NOT NULL,
                co_municipio INTEGER NOT NULL,
                qt_mat_bas INTEGER NOT NULL,
                qt_mat_prof INTEGER NOT NULL,
                qt_mat_esp INTEGER NOT NULL
            );
            ''')
        conn.commit()
    finally:
        cur.close()


def safe_int(value, default=0):
    """Converte valor para inteiro com fallback seguro."""
    if value is None:
        return default
    try:
        v = str(value).strip()
        if v == '':
            return default
        return int(float(v))
    except Exception:
        return default


def map_row_to_instituicao(row):
    """Mapeia uma linha do CSV para uma tupla correspondente às colunas de tb_instituicao.
    Campos esperados no CSV: CO_ENTIDADE, NO_ENTIDADE, CO_UF, CO_MUNICIPIO,
    QT_MAT_BAS, QT_MAT_PROF, QT_MAT_ESP
    """
    codigo = row.get('CO_ENTIDADE') or ''
    nome = row.get('NO_ENTIDADE') or ''
    co_uf = safe_int(row.get('CO_UF'))
    co_mun = safe_int(row.get('CO_MUNICIPIO'))
    qt_mat_bas = safe_int(row.get('QT_MAT_BAS'))
    qt_mat_prof = safe_int(row.get('QT_MAT_PROF'))
    qt_mat_esp = safe_int(row.get('QT_MAT_ESP'))
    return (str(codigo), str(nome), co_uf, co_mun, qt_mat_bas, qt_mat_prof, qt_mat_esp)


def insert_batch(conn, batch, dry_run=False):
    """Insere um lote de registros na tabela."""
    if not batch:
        return 0
    if dry_run:
        return len(batch)
    
    sql = '''INSERT OR IGNORE INTO tb_instituicao
        (codigo, nome, co_uf, co_municipio, qt_mat_bas, qt_mat_prof, qt_mat_esp)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    '''
    cur = conn.cursor()
    try:
        cur.executemany(sql, batch)
        conn.commit()
        return cur.rowcount if cur.rowcount is not None else len(batch)
    finally:
        cur.close()


def migrate(csv_path, db_path, batch_size=1000, dry_run=False, replace=False):
    """Executa a migração dos dados."""
    if not os.path.exists(csv_path):
        print(f"Arquivo CSV não encontrado: {csv_path}")
        return 1

    # abrir conexão (cria arquivo se não existir)
    conn = sqlite3.connect(db_path)
    try:
        ensure_schema(conn)

        if replace and not dry_run:
            print("--replace: removendo dados existentes de tb_instituicao...")
            conn.execute('DELETE FROM tb_instituicao;')
            conn.commit()

        total_read = 0
        total_filtered = 0
        total_inserted = 0
        batch = []

        # abrir CSV com delimitador ';'
        with open(csv_path, 'r', encoding='utf-8', errors='replace') as f:
            reader = csv.DictReader(f, delimiter=';')
            
            for row in reader:
                total_read += 1
                
                # extrair UF (sigla do estado)
                uf = (row.get('SG_UF') or '').strip().upper()
                
                # verificar se é um estado do Nordeste
                if uf in NORDESTE_UFS:
                    total_filtered += 1
                    mapped = map_row_to_instituicao(row)
                    batch.append(mapped)
                    
                    # inserir quando atingir batch_size
                    if len(batch) >= batch_size:
                        inserted = insert_batch(conn, batch, dry_run=dry_run)
                        total_inserted += inserted
                        print(f"Inseridos (lote): {inserted} — total inseridos até agora: {total_inserted}")
                        batch = []

        # inserir resto do lote final
        if batch:
            inserted = insert_batch(conn, batch, dry_run=dry_run)
            total_inserted += inserted

        print("\n--- Resumo da Migração ---")
        print(f"Linhas lidas do CSV: {total_read}")
        print(f"Linhas filtradas (Nordeste): {total_filtered}")
        print(f"Linhas inseridas: {total_inserted} (dry-run={dry_run})")
        if dry_run:
            print("(modo --dry-run: nenhum dado foi gravado no banco)")
        return 0
    
    except Exception as e:
        print(f"Erro durante migração: {e}")
        return 1
    
    finally:
        conn.close()


def main():
    args = parse_args()
    print(f"CSV: {args.csv}")
    print(f"DB: {args.db}")
    print(f"Batch size: {args.batch_size}")
    print(f"Dry run: {args.dry_run}")
    print(f"Replace: {args.replace}")
    print()
    
    rc = migrate(args.csv, args.db, batch_size=args.batch_size, dry_run=args.dry_run, replace=args.replace)
    sys.exit(rc)


if __name__ == '__main__':
    main()
