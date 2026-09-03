-- ============================================================
-- 01 - Fundamentos: SELECT, WHERE, ORDER BY, NULL e CASE
-- Rode com:  make sql FILE=sql/01_fundamentos.sql
-- ============================================================

-- Olhar os dados antes de qualquer coisa. Sempre.
SELECT * FROM clientes LIMIT 5;

-- Escolher colunas e renomear. Prefira nomes que expliquem a métrica.
SELECT
    cliente_id,
    nome,
    uf AS estado,
    data_cadastro
FROM clientes
ORDER BY data_cadastro DESC
LIMIT 10;

-- WHERE filtra linhas ANTES de agrupar.
SELECT nome, categoria, preco_unitario
FROM produtos
WHERE categoria = 'eletronicos'
  AND preco_unitario > 500
ORDER BY preco_unitario DESC;

-- IN, BETWEEN e LIKE cobrem a maior parte dos filtros do dia a dia.
SELECT pedido_id, canal, status, data_pedido
FROM pedidos
WHERE canal IN ('app', 'site')
  AND data_pedido BETWEEN DATE '2025-01-01' AND DATE '2025-03-31'
  AND status <> 'cancelado'
ORDER BY data_pedido
LIMIT 10;

-- NULL não é igual a nada, nem a outro NULL. Use IS NULL / IS NOT NULL.
SELECT COUNT(*) AS clientes_sem_cidade
FROM clientes
WHERE cidade IS NULL;

-- COALESCE troca o NULL por um valor padrão na saída.
SELECT
    COALESCE(uf, 'NAO_INFORMADO') AS estado,
    COUNT(*) AS clientes
FROM clientes
GROUP BY 1
ORDER BY clientes DESC;

-- CASE é o if/else do SQL: cria faixas e categorias derivadas.
SELECT
    nome,
    preco_unitario,
    CASE
        WHEN preco_unitario < 100  THEN 'entrada'
        WHEN preco_unitario < 500  THEN 'medio'
        ELSE 'premium'
    END AS faixa_preco
FROM produtos
ORDER BY preco_unitario;

-- DISTINCT remove duplicatas. Útil para entender a cardinalidade de uma coluna.
SELECT DISTINCT canal FROM pedidos ORDER BY 1;

-- Margem por produto: aritmética em SELECT, arredondada para leitura.
SELECT
    nome,
    categoria,
    preco_unitario,
    custo_unitario,
    ROUND(preco_unitario - custo_unitario, 2) AS margem_reais,
    ROUND(100.0 * (preco_unitario - custo_unitario) / preco_unitario, 1) AS margem_pct
FROM produtos
ORDER BY margem_pct DESC
LIMIT 10;

-- ============================================================
-- DESAFIOS (escreva as queries você mesmo, abaixo desta linha)
--
-- 1. Liste os 5 produtos mais baratos da categoria 'livros'.
-- 2. Quantos clientes existem por segmento? Ordene do maior para o menor.
-- 3. Quais pedidos do canal 'marketplace' foram cancelados em 2024?
-- 4. Classifique os clientes em 'novo' (cadastro em 2025) e 'antigo' (antes disso)
--    e conte quantos há em cada grupo.
-- ============================================================
