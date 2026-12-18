-- ETL: нормалізована БД (схема public з ЛР0) -> зірка

-- Календар: усі дні від першого до останнього замовлення
INSERT INTO star.dim_date
SELECT to_char(d, 'YYYYMMDD')::INT, d::DATE,
       EXTRACT(DAY FROM d), EXTRACT(MONTH FROM d), trim(to_char(d, 'Month')),
       EXTRACT(QUARTER FROM d), EXTRACT(YEAR FROM d),
       EXTRACT(ISODOW FROM d), EXTRACT(ISODOW FROM d) IN (6, 7)
FROM generate_series((SELECT MIN(order_date) FROM public.orders),
                     (SELECT MAX(order_date) FROM public.orders),
                     INTERVAL '1 day') AS d;

-- Книга + автор + категорія в одному вимірі
INSERT INTO star.dim_book (book_id, title, publication_year, author_name, author_country, category_name)
SELECT b.book_id, b.title, b.year, a.name, a.country, c.name
FROM public.books b
JOIN public.authors a    ON a.author_id = b.author_id
JOIN public.categories c ON c.category_id = b.category_id;

INSERT INTO star.dim_customer (customer_id, name, email, city, country)
SELECT customer_id, name, email, city, country FROM public.customers;

-- Факти: один рядок на позицію замовлення
INSERT INTO star.fact_sales (date_key, book_key, customer_key, order_id, order_status,
                             quantity, unit_price, total_amount)
SELECT to_char(o.order_date, 'YYYYMMDD')::INT, db.book_key, dc.customer_key,
       o.order_id, o.status, oi.quantity, oi.unit_price, oi.quantity * oi.unit_price
FROM public.order_items oi
JOIN public.orders o        ON o.order_id = oi.order_id
JOIN star.dim_book db       ON db.book_id = oi.book_id
JOIN star.dim_customer dc   ON dc.customer_id = o.customer_id;
