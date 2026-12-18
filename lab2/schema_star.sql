-- Схема "зірка": одна таблиця фактів і денормалізовані виміри
DROP SCHEMA IF EXISTS star CASCADE;
CREATE SCHEMA star;

CREATE TABLE star.dim_date (
    date_key    INT PRIMARY KEY,          -- YYYYMMDD
    full_date   DATE NOT NULL,
    day         INT,
    month       INT,
    month_name  VARCHAR(12),
    quarter     INT,
    year        INT,
    day_of_week INT,                      -- 1 = понеділок ... 7 = неділя
    is_weekend  BOOLEAN
);

CREATE TABLE star.dim_book (
    book_key         SERIAL PRIMARY KEY,
    book_id          INT,                 -- ключ у джерелі (OLTP)
    title            VARCHAR(200),
    publication_year INT,
    author_name      VARCHAR(100),        -- автор і категорія "розплющені" в одну таблицю
    author_country   VARCHAR(60),
    category_name    VARCHAR(60)
);

CREATE TABLE star.dim_customer (
    customer_key SERIAL PRIMARY KEY,
    customer_id  INT,
    name         VARCHAR(100),
    email        VARCHAR(100),
    city         VARCHAR(60),
    country      VARCHAR(60)
);

CREATE TABLE star.fact_sales (
    sale_key     SERIAL PRIMARY KEY,
    date_key     INT NOT NULL REFERENCES star.dim_date(date_key),
    book_key     INT NOT NULL REFERENCES star.dim_book(book_key),
    customer_key INT NOT NULL REFERENCES star.dim_customer(customer_key),
    order_id     INT,                     -- degenerate dimension
    order_status VARCHAR(20),
    quantity     INT NOT NULL,
    unit_price   NUMERIC(8,2) NOT NULL,
    total_amount NUMERIC(10,2) NOT NULL
);

CREATE INDEX idx_star_fact_date     ON star.fact_sales(date_key);
CREATE INDEX idx_star_fact_book     ON star.fact_sales(book_key);
CREATE INDEX idx_star_fact_customer ON star.fact_sales(customer_key);
