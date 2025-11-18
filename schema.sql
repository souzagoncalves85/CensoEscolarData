CREATE TABLE IF NOT EXISTS tb_instituicao (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        codigo TEXT NOT NULL UNIQUE,
        nome TEXT NOT NULL,
        co_uf INTEGER NOT NULL,
        co_municipio INTEGER NOT NULL,
        qt_mat_bas INTEGER NOT NULL,
        qt_mat_prof INTEGER NOT NULL,
        qt_mat_esp INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS tb_usuario (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT NOT NULL,
        cpf TEXT NOT NULL UNIQUE,
        nascimento DATE NOT NULL
);

-- Índices para otimizar buscas e ordenações (para volumes grandes)
CREATE INDEX IF NOT EXISTS idx_instituicao_co_uf ON tb_instituicao(co_uf);
CREATE INDEX IF NOT EXISTS idx_instituicao_co_municipio ON tb_instituicao(co_municipio);
CREATE INDEX IF NOT EXISTS idx_instituicao_nome ON tb_instituicao(nome);
CREATE INDEX IF NOT EXISTS idx_usuario_cpf ON tb_usuario(cpf);
