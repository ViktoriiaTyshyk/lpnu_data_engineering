CREATE TABLE authors (
    author_id SERIAL PRIMARY KEY,
    name      VARCHAR(100) NOT NULL,
    country   VARCHAR(60)
);

CREATE TABLE books (
    book_id   SERIAL PRIMARY KEY,
    title     VARCHAR(200) NOT NULL,
    year      INT,
    price     NUMERIC(8,2),
    author_id INT REFERENCES authors(author_id) ON DELETE CASCADE
);