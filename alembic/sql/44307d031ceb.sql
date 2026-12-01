BEGIN;

CREATE TABLE alembic_version (
    version_num VARCHAR(32) NOT NULL, 
    CONSTRAINT alembic_version_pkc PRIMARY KEY (version_num)
);

-- Running upgrade  -> 24920534de6c

CREATE TABLE product (
    nome VARCHAR(100) NOT NULL, 
    id VARCHAR(50) NOT NULL, 
    descricao VARCHAR(250) NOT NULL, 
    imagem VARCHAR(900), 
    categorias JSON, 
    link VARCHAR(150), 
    preco FLOAT NOT NULL, 
    categoria VARCHAR(2) NOT NULL, 
    alias VARCHAR(50), 
    PRIMARY KEY (id)
);

CREATE TABLE "user" (
    id VARCHAR(300) NOT NULL, 
    "user" VARCHAR(100), 
    password VARCHAR(300), 
    cart JSON, 
    PRIMARY KEY (id), 
    UNIQUE ("user")
);

INSERT INTO alembic_version (version_num) VALUES ('24920534de6c') RETURNING alembic_version.version_num;

-- Running upgrade 24920534de6c -> 07f8c081dc97

ALTER TABLE "user" ENABLE ROW LEVEL SECURITY;

DROP POLICY IF EXISTS select_user_policy ON "user";

DROP POLICY IF EXISTS update_user_policy ON "user";

DROP POLICY IF EXISTS delete_user_policy on "user";

CREATE POLICY select_user_policy ON "user"
        FOR SELECT
        USING (id = current_setting('app.current_id', true));

CREATE POLICY update_user_policy ON "user"
            FOR UPDATE
            USING (id = current_setting('app.current_id', true))
            WITH CHECK (id = current_setting('app.current_id', true));

CREATE POLICY delete_user_policy ON "user"
            FOR DELETE
            USING (id = current_setting('app.current_id', true));

UPDATE alembic_version SET version_num='07f8c081dc97' WHERE alembic_version.version_num = '24920534de6c';

-- Running upgrade 07f8c081dc97 -> 917708c57fd9

ALTER TABLE product RENAME TO products;

ALTER TABLE "user" RENAME TO users;

UPDATE alembic_version SET version_num='917708c57fd9' WHERE alembic_version.version_num = '07f8c081dc97';

-- Running upgrade 917708c57fd9 -> 44307d031ceb

ALTER TABLE products ADD COLUMN ts_vector_product TSVECTOR GENERATED ALWAYS AS (to_tsvector('portuguese', nome || '' || descricao)) STORED NOT NULL;

CREATE INDEX ix_nome_descricao__tsvector ON products USING gin (ts_vector_product);

UPDATE alembic_version SET version_num='44307d031ceb' WHERE alembic_version.version_num = '917708c57fd9';

COMMIT;

