DROP TABLE IF EXISTS order_items, orders, books, customers, categories, authors CASCADE;

CREATE TABLE authors (
    author_id SERIAL PRIMARY KEY,
    name      VARCHAR(100) NOT NULL,
    country   VARCHAR(60)
);

CREATE TABLE categories (
    category_id SERIAL PRIMARY KEY,
    name        VARCHAR(60) NOT NULL
);

CREATE TABLE books (
    book_id     SERIAL PRIMARY KEY,
    title       VARCHAR(200) NOT NULL,
    year        INT,
    price       NUMERIC(8,2),
    author_id   INT REFERENCES authors(author_id) ON DELETE CASCADE,
    category_id INT REFERENCES categories(category_id)
);

CREATE TABLE customers (
    customer_id SERIAL PRIMARY KEY,
    name        VARCHAR(100) NOT NULL,
    email       VARCHAR(100),
    city        VARCHAR(60),
    country     VARCHAR(60)
);

CREATE TABLE orders (
    order_id    SERIAL PRIMARY KEY,
    customer_id INT REFERENCES customers(customer_id) ON DELETE CASCADE,
    order_date  DATE NOT NULL,
    status      VARCHAR(20)
);

CREATE TABLE order_items (
    order_item_id SERIAL PRIMARY KEY,
    order_id      INT REFERENCES orders(order_id) ON DELETE CASCADE,
    book_id       INT REFERENCES books(book_id) ON DELETE CASCADE,
    quantity      INT NOT NULL,
    unit_price    NUMERIC(8,2) NOT NULL
);