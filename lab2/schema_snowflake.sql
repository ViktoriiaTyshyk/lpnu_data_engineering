-- Схема "сніжинка": ті самі факти, але виміри нормалізовані до підвимірів
DROP SCHEMA IF EXISTS snowflake CASCADE;
CREATE SCHEMA snowflake;

-- Ієрархія часу: рік -> квартал -> місяць -> день
CREATE TABLE snowflake.dim_year (
    year_key INT PRIMARY KEY,
    year     INT NOT NULL
);
CREATE TABLE snowflake.dim_quarter (
    quarter_key INT PRIMARY KEY,                 -- YYYYQ
    year_key    INT NOT NULL REFERENCES snowflake.dim_year(year_key),
    quarter     INT NOT NULL
);
CREATE TABLE snowflake.dim_month (
    month_key   INT PRIMARY KEY,                 -- YYYYMM
    quarter_key INT NOT NULL REFERENCES snowflake.dim_quarter(quarter_key),
    month       INT NOT NULL,
    month_name  VARCHAR(12)
);
CREATE TABLE snowflake.dim_date (
    date_key    INT PRIMARY KEY,                 -- YYYYMMDD
    full_date   DATE NOT NULL,
    day         INT,
    month_key   INT NOT NULL REFERENCES snowflake.dim_month(month_key),
    day_of_week INT,
    is_weekend  BOOLEAN
);

-- Географія: країна -> місто -> клієнт; країна -> автор
CREATE TABLE snowflake.dim_country (
    country_key  SERIAL PRIMARY KEY,
    country_name VARCHAR(60) UNIQUE NOT NULL
);
CREATE TABLE snowflake.dim_city (
    city_key    SERIAL PRIMARY KEY,
    city_name   VARCHAR(60) NOT NULL,
    country_key INT NOT NULL REFERENCES snowflake.dim_country(country_key),
    UNIQUE (city_name, country_key)
);
CREATE TABLE snowflake.dim_customer (
    customer_key SERIAL PRIMARY KEY,
    customer_id  INT,
    name         VARCHAR(100),
    email        VARCHAR(100),
    city_key     INT NOT NULL REFERENCES snowflake.dim_city(city_key)
);

-- Книги: автор і категорія винесені в окремі таблиці
CREATE TABLE snowflake.dim_author (
    author_key  SERIAL PRIMARY KEY,
    author_id   INT,
    name        VARCHAR(100),
    country_key INT REFERENCES snowflake.dim_country(country_key)
);
CREATE TABLE snowflake.dim_category (
    category_key  SERIAL PRIMARY KEY,
    category_id   INT,
    category_name VARCHAR(60)
);
CREATE TABLE snowflake.dim_book (
    book_key         SERIAL PRIMARY KEY,
    book_id          INT,
    title            VARCHAR(200),
    publication_year INT,
    author_key       INT NOT NULL REFERENCES snowflake.dim_author(author_key),
    category_key     INT NOT NULL REFERENCES snowflake.dim_category(category_key)
);

CREATE TABLE snowflake.fact_sales (
    sale_key     SERIAL PRIMARY KEY,
    date_key     INT NOT NULL REFERENCES snowflake.dim_date(date_key),
    book_key     INT NOT NULL REFERENCES snowflake.dim_book(book_key),
    customer_key INT NOT NULL REFERENCES snowflake.dim_customer(customer_key),
    order_id     INT,
    order_status VARCHAR(20),
    quantity     INT NOT NULL,
    unit_price   NUMERIC(8,2) NOT NULL,
    total_amount NUMERIC(10,2) NOT NULL
);

CREATE INDEX idx_snow_fact_date     ON snowflake.fact_sales(date_key);
CREATE INDEX idx_snow_fact_book     ON snowflake.fact_sales(book_key);
CREATE INDEX idx_snow_fact_customer ON snowflake.fact_sales(customer_key);
