-- ============================================================
-- 03 - Agregações: GROUP BY, HAVING e métricas de negócio
-- Rode com:  make sql FILE=sql/03_agregacoes.sql
--
-- Ordem lógica do SQL (não é a ordem em que você escreve):
--   FROM -> WHERE -> GROUP BY -> HAVING -> SELECT -> ORDER BY -> LIMIT
-- Por isso WHERE não enxerga apelidos do SELECT, e HAVING filtra agregados.
-- ============================================================

-- As cinco funções que resolvem 90% dos casos.
SELECT
    COUNT(*)                     AS pedidos,
    COUNT(DISTINCT cliente_id)   AS clientes_distintos,
    MIN(data_pedido)             AS primeiro_pedido,
    MAX(data_pedido)             AS ultimo_pedido
FROM pedidos;

-- GROUP BY simples, com filtro em WHERE (linhas) antes de agrupar.
SELECT
    canal,
    COUNT(*) AS pedidos
FROM pedidos
WHERE status <> 'cancelado'
GROUP BY canal
ORDER BY pedidos DESC;

-- HAVING filtra DEPOIS da agregação: aqui, categorias com muito volume.
SELECT
    pr.categoria,
    SUM(i.quantidade) AS unidades
FROM itens_pedido AS i
JOIN produtos AS pr ON pr.produto_id = i.produto_id
GROUP BY pr.categoria
HAVING SUM(i.quantidade) > 4000
ORDER BY unidades DESC;

-- Série temporal: date_trunc joga a data para o início do mês.
SELECT
    date_trunc('month', p.data_pedido) AS mes,
    COUNT(DISTINCT p.pedido_id) AS pedidos,
    ROUND(SUM(i.quantidade * i.preco_unitario * (1 - i.desconto)), 2) AS faturamento
FROM pedidos AS p
JOIN itens_pedido AS i ON i.pedido_id = p.pedido_id
WHERE p.status <> 'cancelado'
GROUP BY 1
ORDER BY 1
LIMIT 12;

-- Ticket médio: cuidado para dividir faturamento por PEDIDOS, não por itens.
SELECT
    p.canal,
    COUNT(DISTINCT p.pedido_id) AS pedidos,
    ROUND(SUM(i.quantidade * i.preco_unitario * (1 - i.desconto)), 2) AS faturamento,
    ROUND(
        SUM(i.quantidade * i.preco_unitario * (1 - i.desconto))
        / COUNT(DISTINCT p.pedido_id), 2
    ) AS ticket_medio
FROM pedidos AS p
JOIN itens_pedido AS i ON i.pedido_id = p.pedido_id
WHERE p.status <> 'cancelado'
GROUP BY p.canal
ORDER BY faturamento DESC;

-- Agregação condicional: FILTER (ou SUM(CASE...)) cria várias métricas de uma vez.
SELECT
    canal,
    COUNT(*)                                   AS total,
    COUNT(*) FILTER (WHERE status = 'entregue') AS entregues,
    COUNT(*) FILTER (WHERE status = 'cancelado') AS cancelados,
    ROUND(100.0 * COUNT(*) FILTER (WHERE status = 'cancelado') / COUNT(*), 1) AS pct_cancelamento
FROM pedidos
GROUP BY canal
ORDER BY pct_cancelamento DESC;

-- Margem por categoria: junta preço praticado com custo do produto.
SELECT
    pr.categoria,
    ROUND(SUM(i.quantidade * i.preco_unitario * (1 - i.desconto)), 2) AS receita,
    ROUND(SUM(i.quantidade * pr.custo_unitario), 2)                   AS custo,
    ROUND(SUM(i.quantidade * (i.preco_unitario * (1 - i.desconto) - pr.custo_unitario)), 2) AS lucro
FROM itens_pedido AS i
JOIN produtos AS pr ON pr.produto_id = i.produto_id
JOIN pedidos  AS p  ON p.pedido_id   = i.pedido_id
WHERE p.status <> 'cancelado'
GROUP BY pr.categoria
ORDER BY lucro DESC;

-- ============================================================
-- DESAFIOS
--
-- 1. Faturamento por segmento de cliente, do maior para o menor.
-- 2. Quantos pedidos por dia da semana? (dica: dayname ou dayofweek)
-- 3. Qual mês de 2025 teve o maior ticket médio?
-- 4. Liste as categorias cuja margem percentual média fica abaixo de 40%.
-- ============================================================
