-- ETL: нормалізована БД (схема public з ЛР0) -> сніжинка

CREATE TEMP TABLE tmp_dates AS
SELECT d::DATE AS d
FROM generate_series((SELECT MIN(order_date) FROM public.orders),
                     (SELECT MAX(order_date) FROM public.orders),
                     INTERVAL '1 day') AS d;

INSERT INTO snowflake.dim_year (year_key, year)
SELECT DISTINCT EXTRACT(YEAR FROM d)::INT, EXTRACT(YEAR FROM d)::INT FROM tmp_dates;

INSERT INTO snowflake.dim_quarter (quarter_key, year_key, quarter)
SELECT DISTINCT EXTRACT(YEAR FROM d)::INT * 10 + EXTRACT(QUARTER FROM d)::INT,
       EXTRACT(YEAR FROM d)::INT, EXTRACT(QUARTER FROM d)::INT
FROM tmp_dates;

INSERT INTO snowflake.dim_month (month_key, quarter_key, month, month_name)
SELECT DISTINCT to_char(d, 'YYYYMM')::INT,
       EXTRACT(YEAR FROM d)::INT * 10 + EXTRACT(QUARTER FROM d)::INT,
       EXTRACT(MONTH FROM d)::INT, trim(to_char(d, 'Month'))
FROM tmp_dates;

INSERT INTO snowflake.dim_date (date_key, full_date, day, month_key, day_of_week, is_weekend)
SELECT to_char(d, 'YYYYMMDD')::INT, d, EXTRACT(DAY FROM d)::INT, to_char(d, 'YYYYMM')::INT,
       EXTRACT(ISODOW FROM d)::INT, EXTRACT(ISODOW FROM d) IN (6, 7)
FROM tmp_dates;

-- Країни з клієнтів та авторів
INSERT INTO snowflake.dim_country (country_name)
SELECT country FROM public.customers WHERE country IS NOT NULL
UNION
SELECT country FROM public.authors WHERE country IS NOT NULL;

INSERT INTO snowflake.dim_city (city_name, country_key)
SELECT DISTINCT c.city, k.country_key
FROM public.customers c
JOIN snowflake.dim_country k ON k.country_name = c.country;

INSERT INTO snowflake.dim_customer (customer_id, name, email, city_key)
SELECT c.customer_id, c.name, c.email, ci.city_key
FROM public.customers c
JOIN snowflake.dim_country k ON k.country_name = c.country
JOIN snowflake.dim_city ci   ON ci.city_name = c.city AND ci.country_key = k.country_key;

INSERT INTO snowflake.dim_author (author_id, name, country_key)
SELECT a.author_id, a.name, k.country_key
FROM public.authors a
LEFT JOIN snowflake.dim_country k ON k.country_name = a.country;

INSERT INTO snowflake.dim_category (category_id, category_name)
SELECT category_id, name FROM public.categories;

INSERT INTO snowflake.dim_book (book_id, title, publication_year, author_key, category_key)
SELECT b.book_id, b.title, b.year, da.author_key, dc.category_key
FROM public.books b
JOIN snowflake.dim_author da   ON da.author_id = b.author_id
JOIN snowflake.dim_category dc ON dc.category_id = b.category_id;

INSERT INTO snowflake.fact_sales (date_key, book_key, customer_key, order_id, order_status,
                                  quantity, unit_price, total_amount)
SELECT to_char(o.order_date, 'YYYYMMDD')::INT, db.book_key, dcu.customer_key,
       o.order_id, o.status, oi.quantity, oi.unit_price, oi.quantity * oi.unit_price
FROM public.order_items oi
JOIN public.orders o            ON o.order_id = oi.order_id
JOIN snowflake.dim_book db      ON db.book_id = oi.book_id
JOIN snowflake.dim_customer dcu ON dcu.customer_id = o.customer_id;

DROP TABLE tmp_dates;
