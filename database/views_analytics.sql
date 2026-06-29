-- Fase 1: Fundação do Banco de Dados (Star Schema)
-- Script de criação da View Analítica para o Dashboard.

CREATE OR ALTER VIEW VwDashboardAtendimentos AS
SELECT
    -- Chaves e IDs
    f.AtendimentoID,
    f.DataAtendimento,

    -- Dimensão Estabelecimento
    de.CodigoCNES,
    de.NomeEstabelecimento,

    -- Dimensão Procedimento
    dp.CodigoProcedimento,
    dp.NomeProcedimento,
    dp.Complexidade,

    -- Atributo Degenerado no Fato
    f.CaraterAtendimento,

    -- Métrica
    f.Quantidade,

    -- Classificação Semântica (Regra de Negócio)
    -- Se o nome do procedimento contiver padrões de urgência, classifica como 'Emergência'.
    -- Caso contrário, classifica como 'Ambulatorial'.
    CASE
        WHEN
            UPPER(dp.NomeProcedimento) LIKE 
%URGENCIA%
 OR
            UPPER(dp.NomeProcedimento) LIKE 
%PRONTO ATENDIMENTO%
 OR
            UPPER(dp.NomeProcedimento) LIKE 
%ACOLHIMENTO%
 OR
            UPPER(dp.NomeProcedimento) LIKE 
%IMOBILIZACAO%
        THEN 'Emergência'
        ELSE 'Ambulatorial'
    END AS TipoAtendimento

FROM
    FatoAtendimento f
JOIN
    DimEstabelecimento de ON f.EstabelecimentoKey = de.EstabelecimentoKey
JOIN
    DimProcedimento dp ON f.ProcedimentoKey = dp.ProcedimentoKey;
GO
