-- ==========================================================================
-- Liga Sudoers - esquema do banco do curso.
-- Roda uma vez, na primeira subida do banco, ANTES da carga do momento.
--
--   public : as 6 tabelas OLTP em 3a forma normal, compativeis com
--            postgresql-init/oltp.sql do repo jornada_dados (sem mudanca).
--   liga   : o UNIVERSO INTEIRO do gerador v1 (todas as entidades e campos:
--            fraude e motivo, aneis, dispositivos, campos completos das
--            pessoas, eventos de clique e reviews).
-- ==========================================================================

-- --------------------------------------------------------------------------
-- public: OLTP (compativel com jornada_dados)
-- --------------------------------------------------------------------------
CREATE TABLE public.pessoas (
    id          bigint PRIMARY KEY,
    nome        varchar(255) NOT NULL,
    sexo        varchar(1)   NOT NULL DEFAULT 'M',
    dt_nasc     date         NOT NULL,
    created_at  timestamp DEFAULT now(),
    updated_at  timestamp DEFAULT now()
);

CREATE TABLE public.categorias (
    id          serial PRIMARY KEY,
    descricao   varchar(255) NOT NULL,
    created_at  timestamp DEFAULT now(),
    updated_at  timestamp DEFAULT now()
);

CREATE TABLE public.produtos (
    id            serial PRIMARY KEY,
    id_categoria  integer NOT NULL,
    descricao     varchar(255) NOT NULL,
    valor_unit    numeric(10,2) NOT NULL,
    created_at    timestamp DEFAULT now(),
    updated_at    timestamp DEFAULT now(),
    CONSTRAINT fk_categoria FOREIGN KEY (id_categoria) REFERENCES public.categorias (id)
);

CREATE TABLE public.pedidos (
    id           serial PRIMARY KEY,
    id_pessoa    bigint NOT NULL,
    dt_venda     timestamp NOT NULL,
    valor_total  numeric(10,2) NOT NULL,
    created_at   timestamp DEFAULT now(),
    updated_at   timestamp DEFAULT now(),
    CONSTRAINT fk_pedidos_pessoa FOREIGN KEY (id_pessoa) REFERENCES public.pessoas (id)
);

CREATE TABLE public.itens_pedidos (
    id_pedido    integer NOT NULL,
    id_produto   integer NOT NULL,
    qtde         integer NOT NULL,
    valor_total  numeric(10,2) NOT NULL,
    created_at   timestamp DEFAULT now(),
    updated_at   timestamp DEFAULT now(),
    CONSTRAINT pkey_itens_pedidos PRIMARY KEY (id_pedido, id_produto),
    CONSTRAINT fk_itens_pedido  FOREIGN KEY (id_pedido)  REFERENCES public.pedidos (id),
    CONSTRAINT fk_itens_produto FOREIGN KEY (id_produto) REFERENCES public.produtos (id)
);

CREATE TABLE public.auditoria_pedidos (
    id_pedido    integer PRIMARY KEY,
    dispositivo  varchar(50) NOT NULL,
    geohash      varchar(50) NOT NULL,
    telefone     varchar(20) NOT NULL,
    created_at   timestamp DEFAULT now(),
    updated_at   timestamp DEFAULT now(),
    CONSTRAINT fk_auditoria_pedido FOREIGN KEY (id_pedido) REFERENCES public.pedidos (id)
);

-- --------------------------------------------------------------------------
-- liga: universo inteiro do gerador v1
-- Campos aninhados (atributos, atributos_esperados) ficam como JSON em coluna
-- text: o COPY os devolve byte a byte; casteie com ::jsonb quando precisar.
-- --------------------------------------------------------------------------
CREATE SCHEMA IF NOT EXISTS liga;

CREATE TABLE liga.categorias (
    id                   integer PRIMARY KEY,
    descricao            text NOT NULL,
    atributos_esperados  text NOT NULL          -- JSON (array)
);

CREATE TABLE liga.produtos (
    id            integer PRIMARY KEY,
    id_categoria  integer NOT NULL,
    categoria     text NOT NULL,
    descricao     text NOT NULL,
    valor_unit    numeric(10,2) NOT NULL,
    atributos     text NOT NULL,                -- JSON (objeto por categoria)
    estoque       integer NOT NULL,
    ativo         boolean NOT NULL,
    CONSTRAINT fk_liga_prod_cat FOREIGN KEY (id_categoria) REFERENCES liga.categorias (id)
);

CREATE TABLE liga.pessoas (
    id                  bigint PRIMARY KEY,
    nome                text NOT NULL,
    sexo                text NOT NULL,
    dt_nasc             date NOT NULL,
    cpf                 text NOT NULL,
    email               text NOT NULL,
    telefone            text NOT NULL,
    uf                  text NOT NULL,
    cidade              text NOT NULL,
    dispositivo_padrao  text NOT NULL,
    device_id           text NOT NULL,
    created_at          timestamp NOT NULL
);

CREATE TABLE liga.dispositivos (
    device_id      text PRIMARY KEY,
    modelo         text NOT NULL,
    so             text NOT NULL,
    qtd_donos      integer NOT NULL,
    compartilhado  boolean NOT NULL
);

CREATE TABLE liga.pedidos (
    id             integer PRIMARY KEY,
    id_pessoa      bigint NOT NULL,
    dt_venda       timestamp NOT NULL,
    valor_total    numeric(10,2) NOT NULL,
    fraude         boolean NOT NULL,
    motivo_fraude  text,                         -- NULL quando nao e fraude
    geohash        text NOT NULL,
    lat            numeric(9,6) NOT NULL,
    lon            numeric(9,6) NOT NULL,
    dispositivo    text NOT NULL,
    device_id      text NOT NULL,
    uf             text NOT NULL,
    telefone       text NOT NULL,
    CONSTRAINT fk_liga_ped_pessoa FOREIGN KEY (id_pessoa) REFERENCES liga.pessoas (id)
);

CREATE TABLE liga.itens_pedidos (
    id_pedido    integer NOT NULL,
    id_produto   integer NOT NULL,
    descricao    text NOT NULL,
    categoria    text NOT NULL,
    qtde         integer NOT NULL,
    valor_unit   numeric(10,2) NOT NULL,
    valor_total  numeric(10,2) NOT NULL,
    CONSTRAINT pkey_liga_itens PRIMARY KEY (id_pedido, id_produto),
    CONSTRAINT fk_liga_itens_pedido  FOREIGN KEY (id_pedido)  REFERENCES liga.pedidos (id),
    CONSTRAINT fk_liga_itens_produto FOREIGN KEY (id_produto) REFERENCES liga.produtos (id)
);

CREATE TABLE liga.eventos (
    id           bigint PRIMARY KEY,
    id_pessoa    bigint NOT NULL,
    ts           timestamp NOT NULL,
    dia          date NOT NULL,
    id_sessao    text NOT NULL,
    tipo_evento  text NOT NULL,
    id_produto   integer NOT NULL,
    categoria    text NOT NULL,
    dispositivo  text NOT NULL,
    device_id    text NOT NULL,
    geohash      text NOT NULL,
    duracao_ms   integer NOT NULL,
    CONSTRAINT fk_liga_ev_pessoa FOREIGN KEY (id_pessoa) REFERENCES liga.pessoas (id)
);

CREATE TABLE liga.reviews (
    id                 integer PRIMARY KEY,
    id_produto         integer NOT NULL,
    id_pessoa          bigint NOT NULL,
    id_pedido          integer NOT NULL,
    nota               integer NOT NULL,
    titulo             text NOT NULL,
    comentario         text NOT NULL,
    compra_verificada  boolean NOT NULL,
    created_at         timestamp NOT NULL,
    CONSTRAINT fk_liga_rev_pedido  FOREIGN KEY (id_pedido)  REFERENCES liga.pedidos (id),
    CONSTRAINT fk_liga_rev_produto FOREIGN KEY (id_produto) REFERENCES liga.produtos (id),
    CONSTRAINT fk_liga_rev_pessoa  FOREIGN KEY (id_pessoa)  REFERENCES liga.pessoas (id)
);

CREATE TABLE liga.aneis_fraude (
    id_anel      integer PRIMARY KEY,
    dispositivo  text NOT NULL,
    device_id    text NOT NULL,
    telefone     text NOT NULL
);

CREATE TABLE liga.aneis_fraude_membros (
    id_anel    integer NOT NULL,
    id_pessoa  bigint NOT NULL,
    CONSTRAINT pkey_liga_anel_membro PRIMARY KEY (id_anel, id_pessoa),
    CONSTRAINT fk_liga_anel   FOREIGN KEY (id_anel)   REFERENCES liga.aneis_fraude (id_anel),
    CONSTRAINT fk_liga_membro FOREIGN KEY (id_pessoa) REFERENCES liga.pessoas (id)
);

-- Registro do momento carregado (nome + MOMENTO.json).
CREATE TABLE liga.momento (
    nome          text PRIMARY KEY,
    conteudo      jsonb NOT NULL,
    carregado_em  timestamptz NOT NULL DEFAULT now()
);
