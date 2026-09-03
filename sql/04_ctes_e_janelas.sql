-- ============================================================
-- 04 - CTEs e Window Functions
-- Rode com:  make sql FILE=sql/04_ctes_e_janelas.sql
--
-- CTE (WITH) nomeia um passo intermediário: a query vira uma receita
-- legível de cima para baixo, em vez de subqueries aninhadas.
--
-- Window function agrega SEM colapsar as linhas: cada linha continua
-- existindo e ganha o valor calculado sobre a "janela" (OVER (...)).
-- ============================================================

-- Base reaproveitada: uma linha por item vendido, já com o valor líquido.
WITH vendas AS (
    SELECT
        p.pedido_id,
        p.cliente_id,
        p.data_pedido,
        p.canal,
        pr.categoria,
        pr.nome AS produto,
        i.quantidade * i.preco_unitario * (1 - i.desconto) AS valor
    FROM pedidos AS p
    JOIN itens_pedido AS i  ON i.pedido_id  = p.pedido_id
    JOIN produtos     AS pr ON pr.produto_id = i.produto_id
    WHERE p.status <> 'cancelado'
)
SELECT categoria, COUNT(*) AS itens, ROUND(SUM(valor), 2) AS receita
FROM vendas
GROUP BY categoria
ORDER BY receita DESC;

-- ROW_NUMBER + PARTITION BY: ranking DENTRO de cada grupo.
-- QUALIFY filtra o resultado da window function (equivale a envolver em subquery).
WITH receita_produto AS (
    SELECT
        pr.categoria,
        pr.nome AS produto,
        SUM(i.quantidade * i.preco_unitario * (1 - i.desconto)) AS receita
    FROM itens_pedido AS i
    JOIN produtos AS pr ON pr.produto_id = i.produto_id
    JOIN pedidos  AS p  ON p.pedido_id   = i.pedido_id
    WHERE p.status <> 'cancelado'
    GROUP BY 1, 2
)
SELECT
    categoria,
    produto,
    ROUND(receita, 2) AS receita,
    ROW_NUMBER() OVER (PARTITION BY categoria ORDER BY receita DESC) AS posicao
FROM receita_produto
QUALIFY posicao <= 2
ORDER BY categoria, posicao;

-- Percentual sobre o total: agregado da janela inteira ao lado da linha.
SELECT
    canal,
    COUNT(*) AS pedidos,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS pct_do_total
FROM pedidos
GROUP BY canal
ORDER BY pedidos DESC;

-- LAG: compara a linha atual com a anterior. Base de qualquer "variação MoM".
WITH mensal AS (
    SELECT
        date_trunc('month', p.data_pedido) AS mes,
        SUM(i.quantidade * i.preco_unitario * (1 - i.desconto)) AS receita
    FROM pedidos AS p
    JOIN itens_pedido AS i ON i.pedido_id = p.pedido_id
    WHERE p.status <> 'cancelado'
    GROUP BY 1
)
SELECT
    mes,
    ROUND(receita, 2) AS receita,
    ROUND(LAG(receita) OVER (ORDER BY mes), 2) AS receita_mes_anterior,
    ROUND(100.0 * (receita - LAG(receita) OVER (ORDER BY mes))
          / LAG(receita) OVER (ORDER BY mes), 1) AS variacao_pct
FROM mensal
ORDER BY mes
LIMIT 12;

-- Soma acumulada e média móvel: janelas com ROWS BETWEEN.
WITH mensal AS (
    SELECT
        date_trunc('month', p.data_pedido) AS mes,
        SUM(i.quantidade * i.preco_unitario * (1 - i.desconto)) AS receita
    FROM pedidos AS p
    JOIN itens_pedido AS i ON i.pedido_id = p.pedido_id
    WHERE p.status <> 'cancelado'
    GROUP BY 1
)
SELECT
    mes,
    ROUND(receita, 2) AS receita,
    ROUND(SUM(receita) OVER (ORDER BY mes), 2) AS acumulado,
    ROUND(AVG(receita) OVER (ORDER BY mes ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 2) AS media_movel_3m
FROM mensal
ORDER BY mes
LIMIT 12;

-- Primeiro pedido de cada cliente: window para achar a data e marcar a recompra.
WITH ordenado AS (
    SELECT
        cliente_id,
        pedido_id,
        data_pedido,
        ROW_NUMBER() OVER (PARTITION BY cliente_id ORDER BY data_pedido, pedido_id) AS nr_pedido,
        MIN(data_pedido) OVER (PARTITION BY cliente_id) AS primeira_compra
    FROM pedidos
    WHERE status <> 'cancelado'
)
SELECT
    cliente_id,
    pedido_id,
    data_pedido,
    nr_pedido,
    primeira_compra,
    date_diff('day', primeira_compra, data_pedido) AS dias_desde_a_primeira
FROM ordenado
WHERE cliente_id = 1
ORDER BY nr_pedido
LIMIT 10;

-- NTILE: divide os clientes em faixas de valor (base de uma análise RFM).
WITH valor_cliente AS (
    SELECT
        p.cliente_id,
        SUM(i.quantidade * i.preco_unitario * (1 - i.desconto)) AS total_gasto
    FROM pedidos AS p
    JOIN itens_pedido AS i ON i.pedido_id = p.pedido_id
    WHERE p.status <> 'cancelado'
    GROUP BY 1
),
-- Repare: a window function nao pode aparecer direto no GROUP BY,
-- entao ela e calculada num passo (quartis) e agregada no passo seguinte.
quartis AS (
    SELECT
        cliente_id,
        total_gasto,
        NTILE(4) OVER (ORDER BY total_gasto DESC) AS quartil
    FROM valor_cliente
)
SELECT
    quartil,
    COUNT(*) AS clientes,
    ROUND(MIN(total_gasto), 2) AS gasto_minimo,
    ROUND(MAX(total_gasto), 2) AS gasto_maximo
FROM quartis
GROUP BY quartil
ORDER BY quartil;

-- ============================================================
-- DESAFIOS
--
-- 1. Para cada UF, qual é o produto mais vendido em unidades?
-- 2. Quantos clientes fizeram mais de um pedido? E qual o intervalo médio
--    entre o primeiro e o segundo pedido?
-- 3. Refaça a média móvel usando 6 meses em vez de 3 e compare as curvas.
-- 4. Monte um ranking de clientes por receita usando RANK() e explique
--    a diferença para ROW_NUMBER() quando há empate.
-- ============================================================
