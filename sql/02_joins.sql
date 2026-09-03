-- ============================================================
-- 02 - JOINs: combinando tabelas
-- Rode com:  make sql FILE=sql/02_joins.sql
--
-- Modelo do laboratório:
--   clientes 1---N pedidos 1---N itens_pedido N---1 produtos
-- ============================================================

-- INNER JOIN: só linhas que casam nos dois lados.
SELECT
    p.pedido_id,
    p.data_pedido,
    c.nome AS cliente,
    c.uf
FROM pedidos AS p
INNER JOIN clientes AS c ON c.cliente_id = p.cliente_id
ORDER BY p.data_pedido DESC
LIMIT 10;

-- LEFT JOIN: mantém TUDO da esquerda. Sem pedido, as colunas da direita viram NULL.
SELECT
    c.cliente_id,
    c.nome,
    COUNT(p.pedido_id) AS qtd_pedidos
FROM clientes AS c
LEFT JOIN pedidos AS p ON p.cliente_id = c.cliente_id
GROUP BY c.cliente_id, c.nome
ORDER BY qtd_pedidos, c.cliente_id
LIMIT 10;

-- Anti-join: os que NÃO têm correspondência. Padrão clássico de análise de churn.
SELECT c.cliente_id, c.nome, c.segmento
FROM clientes AS c
LEFT JOIN pedidos AS p ON p.cliente_id = c.cliente_id
WHERE p.pedido_id IS NULL
ORDER BY c.cliente_id
LIMIT 10;

-- Mesma pergunta com NOT EXISTS: costuma ser mais legível e igualmente rápido.
SELECT COUNT(*) AS clientes_sem_pedido
FROM clientes AS c
WHERE NOT EXISTS (
    SELECT 1 FROM pedidos AS p WHERE p.cliente_id = c.cliente_id
);

-- Join de três tabelas: o "grão" do resultado é o item do pedido.
SELECT
    i.item_id,
    p.pedido_id,
    c.nome AS cliente,
    pr.nome AS produto,
    i.quantidade,
    i.preco_unitario,
    i.desconto
FROM itens_pedido AS i
JOIN pedidos  AS p  ON p.pedido_id  = i.pedido_id
JOIN clientes AS c  ON c.cliente_id = p.cliente_id
JOIN produtos AS pr ON pr.produto_id = i.produto_id
ORDER BY i.item_id
LIMIT 10;

-- Cuidado com o grão: depois de um JOIN 1-para-N, COUNT(*) conta ITENS, não pedidos.
-- Use COUNT(DISTINCT ...) quando quiser contar a entidade original.
SELECT
    COUNT(*)                    AS linhas_apos_join,
    COUNT(DISTINCT p.pedido_id) AS pedidos_reais
FROM pedidos AS p
JOIN itens_pedido AS i ON i.pedido_id = p.pedido_id;

-- Faturamento por UF: join + agregação, ignorando pedidos cancelados.
SELECT
    COALESCE(c.uf, 'ND') AS uf,
    COUNT(DISTINCT p.pedido_id) AS pedidos,
    ROUND(SUM(i.quantidade * i.preco_unitario * (1 - i.desconto)), 2) AS faturamento
FROM clientes AS c
JOIN pedidos      AS p ON p.cliente_id = c.cliente_id
JOIN itens_pedido AS i ON i.pedido_id  = p.pedido_id
WHERE p.status <> 'cancelado'
GROUP BY 1
ORDER BY faturamento DESC
LIMIT 10;

-- ============================================================
-- DESAFIOS
--
-- 1. Quais produtos nunca foram vendidos? (dica: anti-join com itens_pedido)
-- 2. Liste os 10 clientes com maior faturamento, mostrando nome, cidade e total.
-- 3. Qual categoria de produto vende mais no canal 'app'?
-- 4. Existem itens_pedido apontando para pedidos que não existem?
--    Escreva a query que provaria isso (integridade referencial).
-- ============================================================
