-- Order level summary showing customer info, purchased products, and payment states.
SELECT
    u.user_id,
    u.first_name || ' ' || u.last_name AS customer_name,
    u.loyalty_tier,
    o.order_id,
    o.order_date,
    o.order_status,
    SUM(oi.quantity) AS total_items,
    ROUND(o.order_total, 2) AS order_total,
    p.payment_method,
    p.payment_status,
    GROUP_CONCAT(pr.name || ' x' || oi.quantity, '; ') AS products_purchased
FROM orders AS o
JOIN users AS u ON u.user_id = o.user_id
JOIN payments AS p ON p.order_id = o.order_id
JOIN order_items AS oi ON oi.order_id = o.order_id
JOIN products AS pr ON pr.product_id = oi.product_id
WHERE p.payment_status != 'refunded'
GROUP BY
    u.user_id,
    o.order_id
ORDER BY
    o.order_date DESC,
    o.order_id DESC;

