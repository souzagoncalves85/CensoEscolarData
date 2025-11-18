# CensoEscolarAPI - SQLite Edition

API REST construída com Flask que manipula dados de instituições de ensino através de um banco de dados SQLite.

## Características

- ✅ **Todos os endpoints usam SQLite** (GET, POST, PUT, DELETE)
- ✅ **Paginação automática** para grandes volumes de dados
- ✅ **Carregamento de JSON** durante inicialização (Atividade 2)
- ✅ **75.000+ registros** de instituições do Nordeste (CSV migrado)
- ✅ **Índices otimizados** para performance com grandes volumes
- ✅ **Validação de dados** nos endpoints de escrita

## Estrutura do Projeto

```
.
├── app.py                      # Aplicação Flask principal
├── initdb.py                   # Script de inicialização do banco (Atividade 2)
├── transferencia.py            # Script de migração CSV → SQLite
├── schema.sql                  # Definição das tabelas e índices
├── helpers/
│   ├── database/
│   │   └── __init__.py         # CRUD e operações do banco de dados
│   └── data/
│       └── __init__.py
├── models/
│   ├── Usuario.py
│   └── InstituicaoEnsino.py
├── data/
│   └── instituicoesensino.json # Dados de instituições (7 registros)
└── test_endpoints.py           # Script de teste dos endpoints
```

## Setup e Inicialização

### 1. Criar o banco de dados e carregar dados

```bash
# Executar script de inicialização (Atividade 2)
python initdb.py
```

Isso irá:
- Criar as tabelas se não existirem
- Inserir usuário padrão em `tb_usuario`
- **Carregar dados do JSON para `tb_instituicao`** (instituicoesensino.json)

### 2. (Opcional) Migrar dados do CSV

Se você deseja carregar os 75.000+ registros do Nordeste do arquivo `microdados_ed_basica_2024.csv`:

```bash
# Migração em modo teste (não grava)
python transferencia.py --dry-run

# Migração real (grava no banco)
python transferencia.py --replace

# Com tamanho de lote customizado
python transferencia.py --batch-size 10000
```

### 3. Rodar a aplicação

```bash
# Com Flask debug ativo
python -m flask --app app run --debug

# Ou diretamente
python app.py
```

A aplicação estará disponível em: **http://127.0.0.1:5000**

## Endpoints da API

### Usuários

| Método | Endpoint | Descrição |
|--------|----------|-----------|
| GET | `/usuarios` | Listar todos os usuários |
| GET | `/usuarios/<id>` | Obter usuário por ID |
| POST | `/usuarios` | Criar novo usuário |

**Exemplo POST /usuarios:**
```json
{
  "nome": "João da Silva",
  "cpf": "00011122255",
  "nascimento": "2000-01-01"
}
```

### Instituições de Ensino

| Método | Endpoint | Descrição |
|--------|----------|-----------|
| GET | `/instituicoesensino` | Listar instituições (com paginação) |
| GET | `/instituicoesensino/<id>` | Obter instituição por ID |
| POST | `/instituicoesensino` | Criar nova instituição |
| PUT | `/instituicoesensino/<id>` | Atualizar instituição |
| DELETE | `/instituicoesensino/<id>` | Deletar instituição |

### Paginação

O endpoint `GET /instituicoesensino` suporta paginação via query parameters:

```bash
# Página 1 com 50 registros por página (padrão)
GET http://127.0.0.1:5000/instituicoesensino?page=1&per_page=50

# Página 2 com 100 registros
GET http://127.0.0.1:5000/instituicoesensino?page=2&per_page=100

# Página 10 com 25 registros
GET http://127.0.0.1:5000/instituicoesensino?page=10&per_page=25
```

**Resposta:**
```json
{
  "data": [
    {
      "id": 1,
      "codigo": "25000012",
      "nome": "EMEF JOAO ALVES",
      "co_uf": 25,
      "co_municipio": 2501005,
      "qt_mat_bas": 779,
      "qt_mat_prof": 0,
      "qt_mat_esp": 43
    },
    ...
  ],
  "total": 7,
  "limit": 50,
  "offset": 0,
  "page": 1,
  "total_pages": 1
}
```

**Exemplo POST /instituicoesensino:**
```json
{
  "codigo": "25000099",
  "nome": "ESCOLA TESTE",
  "co_uf": 25,
  "co_municipio": 2501005,
  "qt_mat_bas": 200,
  "qt_mat_prof": 0,
  "qt_mat_esp": 10
}
```

**Exemplo PUT /instituicoesensino/<id>:**
```json
{
  "nome": "ESCOLA TESTE ATUALIZADA",
  "qt_mat_bas": 250
}
```

## Testes

Execute o script de teste para validar todos os endpoints:

```bash
# Certifique-se de que a aplicação está rodando em outro terminal
python test_endpoints.py
```

O script irá:
- ✓ Testar GET /usuarios
- ✓ Testar POST /usuarios (novo)
- ✓ Testar GET /instituicoesensino (paginação)
- ✓ Testar GET /instituicoesensino com volume grande (500 por página)
- ✓ Testar GET /instituicoesensino/<id>
- ✓ Testar POST, PUT, DELETE /instituicoesensino

## Otimizações para Grande Volume de Dados

### 1. Paginação Automática
- Endpoint `/instituicoesensino` retorna **50 registros por página** por padrão
- Máximo de **1000 registros** por página para evitar timeout
- Com 75.000 registros = 75 páginas com limite de 1000 registros

### 2. Índices no Banco de Dados
Criados em `schema.sql` para otimizar buscas:
```sql
CREATE INDEX idx_instituicao_co_uf ON tb_instituicao(co_uf);
CREATE INDEX idx_instituicao_co_municipio ON tb_instituicao(co_municipio);
CREATE INDEX idx_instituicao_nome ON tb_instituicao(nome);
```

### 3. Constraints UNIQUE
- `codigo` em `tb_instituicao` é UNIQUE (evita duplicatas)
- `cpf` em `tb_usuario` é UNIQUE

### 4. INSERT OR IGNORE
- Ao carregar JSON/CSV, duplicatas são ignoradas silenciosamente
- Permite reexecução segura do `initdb.py` ou `transferencia.py`

## Performance Esperada

Com 75.000+ registros no banco:

| Operação | Tempo Típico |
|----------|-------------|
| GET /instituicoesensino?page=1&per_page=50 | ~50ms |
| GET /instituicoesensino?page=1&per_page=1000 | ~100-150ms |
| POST /instituicoesensino (novo) | ~10-20ms |
| GET /instituicoesensino/<id> | ~5-10ms |

## Branch SQLite

Este projeto está na **branch `sqlite`**, que refatora toda a API para usar SQLite.

Para alternar entre branches:
```bash
git checkout sqlite        # Usar versão SQLite (atual)
git checkout main          # Usar versão original
```

## Logs e Debug

Para ativar logs detalhados da aplicação Flask:

```bash
# Com variável de ambiente
set FLASK_ENV=development
set FLASK_DEBUG=1
python -m flask --app app run
```

## Próximos Passos (Possíveis Melhorias)

- [ ] Adicionar filtros avançados (por UF, município, faixa de matrícula)
- [ ] Implementar cache com Redis
- [ ] Adicionar autenticação JWT
- [ ] Criar endpoints de estatísticas/analytics
- [ ] Suportar busca full-text em nomes
- [ ] Documentação Swagger/OpenAPI

## Licença

Este projeto é parte da disciplina de Programação Web (IFPB).
