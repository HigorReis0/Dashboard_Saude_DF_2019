-- Fase 1: Fundação do Banco de Dados (Star Schema)
-- Script DDL para criação de tabelas, PKs, FKs e Índices.

-- Tabela de Staging para ingestão primária do CSV bruto.
-- Os nomes das colunas correspondem aos do CSV para facilitar a carga inicial.
CREATE TABLE StgAtendimentos (
    id INT,
    i_ano_compt INT,
    i_mes_compt INT,
    i_desc_estab_cnes VARCHAR(255),
    i_desc_proc_realizado VARCHAR(255),
    i_desc_complex_proc VARCHAR(100),
    i_desc_car_int_atend VARCHAR(100),
    i_qtd INT
);
GO

-- Dimensão de Estabelecimentos
-- Armazena dados limpos e únicos dos estabelecimentos de saúde.
CREATE TABLE DimEstabelecimento (
    EstabelecimentoKey INT PRIMARY KEY IDENTITY(1,1),
    CodigoCNES INT UNIQUE, -- Codigo CNES como identificador único
    NomeEstabelecimento VARCHAR(255)
);
GO

-- Dimensão de Procedimentos
-- Armazena dados limpos e únicos dos procedimentos realizados.
CREATE TABLE DimProcedimento (
    ProcedimentoKey INT PRIMARY KEY IDENTITY(1,1),
    CodigoProcedimento BIGINT UNIQUE, -- Códigos de procedimento podem ser números grandes
    NomeProcedimento VARCHAR(255),
    Complexidade VARCHAR(100) -- Ex: 'Média complexidade', 'Atenção Básica'
);
GO

-- Tabela Fato central do modelo Star Schema.
-- Contém as chaves estrangeiras para as dimensões e a métrica principal.
CREATE TABLE FatoAtendimento (
    AtendimentoID INT PRIMARY KEY IDENTITY(1,1),
    EstabelecimentoKey INT,
    ProcedimentoKey INT,
    DataAtendimento DATE, -- Data construída a partir de ano/mês para análise temporal
    CaraterAtendimento VARCHAR(100), -- Ex: 'BPA-C', 'Eletivo'
    Quantidade INT, -- Métrica principal: quantidade de atendimentos/procedimentos

    -- Definição das chaves estrangeiras
    FOREIGN KEY (EstabelecimentoKey) REFERENCES DimEstabelecimento(EstabelecimentoKey),
    FOREIGN KEY (ProcedimentoKey) REFERENCES DimProcedimento(ProcedimentoKey)
);
GO

-- Criação de Índices Não Clusterizados para otimizar a performance das consultas (JOINs)
CREATE INDEX IX_FatoAtendimento_EstabelecimentoKey ON FatoAtendimento(EstabelecimentoKey);
CREATE INDEX IX_FatoAtendimento_ProcedimentoKey ON FatoAtendimento(ProcedimentoKey);
CREATE INDEX IX_FatoAtendimento_DataAtendimento ON FatoAtendimento(DataAtendimento);
GO
