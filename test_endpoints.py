#!/usr/bin/env python3
"""Script de teste dos endpoints da CensoEscolarAPI."""

import requests
import json
import time
from datetime import datetime

BASE_URL = "http://127.0.0.1:5000"

def test_usuarios():
    print("\n=== TESTE: USUÁRIOS ===")
    
    # GET todos
    print("\n1. GET /usuarios")
    r = requests.get(f"{BASE_URL}/usuarios")
    print(f"Status: {r.status_code}, Total: {len(r.json())}")
    
    # GET por ID
    print("\n2. GET /usuarios/1")
    r = requests.get(f"{BASE_URL}/usuarios/1")
    if r.status_code == 200:
        print(f"Status: {r.status_code}, Usuário: {r.json()['nome']}")
    
    # POST novo
    print("\n3. POST /usuarios (novo)")
    new_user = {"nome": "Test User", "cpf": "12345678901", "nascimento": "2000-01-01"}
    r = requests.post(f"{BASE_URL}/usuarios", json=new_user)
    print(f"Status: {r.status_code}")
    if r.status_code == 201:
        print(f"ID: {r.json()['id']}, Nome: {r.json()['nome']}")


def test_instituicoes_pagination():
    print("\n=== TESTE: INSTITUIÇÕES (Paginação) ===")
    
    # GET página 1 (padrão 50 por página)
    print("\n1. GET /instituicoesensino?page=1&per_page=10")
    start = time.time()
    r = requests.get(f"{BASE_URL}/instituicoesensino?page=1&per_page=10")
    elapsed = time.time() - start
    
    if r.status_code == 200:
        data = r.json()
        print(f"Status: {r.status_code}")
        print(f"Total registros: {data['total']}")
        print(f"Página: {data['page']}/{data['total_pages']}")
        print(f"Registros retornados: {len(data['data'])}")
        print(f"Tempo de resposta: {elapsed:.3f}s")
        
        if data['data']:
            print(f"Primeiro registro: {data['data'][0]['nome']}")


def test_instituicoes_large_page():
    print("\n=== TESTE: INSTITUIÇÕES (Volume Grandes) ===")
    
    # GET página maior com 500 por página
    print("\n1. GET /instituicoesensino?page=1&per_page=500")
    start = time.time()
    r = requests.get(f"{BASE_URL}/instituicoesensino?page=1&per_page=500")
    elapsed = time.time() - start
    
    if r.status_code == 200:
        data = r.json()
        print(f"Status: {r.status_code}")
        print(f"Registros retornados: {len(data['data'])}")
        print(f"Tempo de resposta: {elapsed:.3f}s")


def test_instituicoes_by_id():
    print("\n=== TESTE: INSTITUIÇÃO POR ID ===")
    
    print("\n1. GET /instituicoesensino/1")
    r = requests.get(f"{BASE_URL}/instituicoesensino/1")
    if r.status_code == 200:
        inst = r.json()
        print(f"Status: {r.status_code}")
        print(f"Nome: {inst['nome']}")
        print(f"Matrícula Básica: {inst['qt_mat_bas']}")


def test_instituicoes_crud():
    print("\n=== TESTE: INSTITUIÇÕES (CRUD) ===")
    
    # POST nova
    print("\n1. POST /instituicoesensino (nova)")
    new_inst = {
        "codigo": "99999999",
        "nome": "ESCOLA TESTE API",
        "co_uf": 21,
        "co_municipio": 2100055,
        "qt_mat_bas": 100,
        "qt_mat_prof": 10,
        "qt_mat_esp": 5
    }
    r = requests.post(f"{BASE_URL}/instituicoesensino", json=new_inst)
    print(f"Status: {r.status_code}")
    
    if r.status_code == 201:
        inst_id = r.json()['id']
        print(f"ID criado: {inst_id}, Nome: {r.json()['nome']}")
        
        # PUT atualizar
        print(f"\n2. PUT /instituicoesensino/{inst_id}")
        update_data = {"nome": "ESCOLA TESTE ATUALIZADA", "qt_mat_bas": 150}
        r = requests.put(f"{BASE_URL}/instituicoesensino/{inst_id}", json=update_data)
        print(f"Status: {r.status_code}")
        if r.status_code == 200:
            print(f"Nome atualizado: {r.json()['nome']}")
        
        # DELETE
        print(f"\n3. DELETE /instituicoesensino/{inst_id}")
        r = requests.delete(f"{BASE_URL}/instituicoesensino/{inst_id}")
        print(f"Status: {r.status_code}")


def main():
    print("\n" + "="*60)
    print("  CensoEscolarAPI - Teste de Endpoints")
    print(f"  {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*60)
    
    try:
        # Verificar se servidor está rodando
        r = requests.get(f"{BASE_URL}/")
        print(f"\n✓ Servidor está online (versão: {r.json()})")
    except Exception as e:
        print(f"\n✗ Erro ao conectar ao servidor: {e}")
        print("Certifique-se de que a aplicação está rodando em http://127.0.0.1:5000")
        return
    
    try:
        test_usuarios()
        test_instituicoes_pagination()
        test_instituicoes_large_page()
        test_instituicoes_by_id()
        test_instituicoes_crud()
        
        print("\n" + "="*60)
        print("  ✓ Testes concluídos com sucesso!")
        print("="*60 + "\n")
    except Exception as e:
        print(f"\n✗ Erro durante testes: {e}")


if __name__ == "__main__":
    main()
