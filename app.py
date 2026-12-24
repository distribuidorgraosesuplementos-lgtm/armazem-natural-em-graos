origem VARCHAR(100),
                        observacao TEXT,
                        criado_em TIMESTAMPTZ DEFAULT NOW()
                    );

                    CREATE TABLE IF NOT EXISTS financeiro (
                        id BIGSERIAL PRIMARY KEY,
                        venda_id BIGINT REFERENCES vendas(id),
                        tipo VARCHAR(50),
                        categoria VARCHAR(100),
                        descricao TEXT,
                        valor NUMERIC(14,2) NOT NULL,
                        data_lancamento TIMESTAMPTZ DEFAULT NOW()
                    );

                    CREATE TABLE IF NOT EXISTS integracoes (
                        id BIGSERIAL PRIMARY KEY,
                        plataforma VARCHAR(100) UNIQUE NOT NULL,
                        status VARCHAR(50),
                        ultima_sincronizacao TIMESTAMPTZ
                    );

                    CREATE TABLE IF NOT EXISTS logs (
                        id BIGSERIAL PRIMARY KEY,
                        operacao VARCHAR(100),
                        descricao TEXT,
                        criado_em TIMESTAMPTZ DEFAULT NOW()
                    );
                """)

    finally:
        conn.close()


@app.cli.command("init-db")
def init_db_command():
    inicializar_banco()
    print("Banco de dados inicializado com sucesso.")
inicializar_banco()
