"""Одні й ті самі аналітичні запити для трьох моделей даних:
oltp (нормалізована схема public з ЛР0), star (зірка), snowflake (сніжинка).
Кожен запит повертає останнім стовпцем суму виручки, щоб результати можна було звірити.
Скасовані замовлення в аналітику не входять.
"""

QUERIES = {
    
    "Q1: виручка за роком і категорією": {
        "oltp": """
            SELECT EXTRACT(YEAR FROM o.order_date)::INT AS year, c.name AS category,
                   SUM(oi.quantity * oi.unit_price) AS revenue
            FROM public.order_items oi
            JOIN public.orders o     ON o.order_id = oi.order_id
            JOIN public.books b      ON b.book_id = oi.book_id
            JOIN public.categories c ON c.category_id = b.category_id
            WHERE o.status <> 'cancelled'
            GROUP BY 1, 2 ORDER BY 1, 3 DESC""",
        "star": """
            SELECT d.year, b.category_name AS category, SUM(f.total_amount) AS revenue
            FROM star.fact_sales f
            JOIN star.dim_date d ON d.date_key = f.date_key
            JOIN star.dim_book b ON b.book_key = f.book_key
            WHERE f.order_status <> 'cancelled'
            GROUP BY 1, 2 ORDER BY 1, 3 DESC""",
        "snowflake": """
            SELECT y.year, c.category_name AS category, SUM(f.total_amount) AS revenue
            FROM snowflake.fact_sales f
            JOIN snowflake.dim_date d     ON d.date_key = f.date_key
            JOIN snowflake.dim_month m    ON m.month_key = d.month_key
            JOIN snowflake.dim_quarter q  ON q.quarter_key = m.quarter_key
            JOIN snowflake.dim_year y     ON y.year_key = q.year_key
            JOIN snowflake.dim_book b     ON b.book_key = f.book_key
            JOIN snowflake.dim_category c ON c.category_key = b.category_key
            WHERE f.order_status <> 'cancelled'
            GROUP BY 1, 2 ORDER BY 1, 3 DESC""",
    },
    
    "Q2: виручка за країною клієнта і кварталом": {
        "oltp": """
            SELECT cu.country, EXTRACT(YEAR FROM o.order_date)::INT AS year,
                   EXTRACT(QUARTER FROM o.order_date)::INT AS quarter,
                   SUM(oi.quantity * oi.unit_price) AS revenue
            FROM public.order_items oi
            JOIN public.orders o     ON o.order_id = oi.order_id
            JOIN public.customers cu ON cu.customer_id = o.customer_id
            WHERE o.status <> 'cancelled'
            GROUP BY 1, 2, 3 ORDER BY 1, 2, 3""",
        "star": """
            SELECT cu.country, d.year, d.quarter, SUM(f.total_amount) AS revenue
            FROM star.fact_sales f
            JOIN star.dim_date d      ON d.date_key = f.date_key
            JOIN star.dim_customer cu ON cu.customer_key = f.customer_key
            WHERE f.order_status <> 'cancelled'
            GROUP BY 1, 2, 3 ORDER BY 1, 2, 3""",
        "snowflake": """
            SELECT k.country_name AS country, y.year, q.quarter, SUM(f.total_amount) AS revenue
            FROM snowflake.fact_sales f
            JOIN snowflake.dim_date d      ON d.date_key = f.date_key
            JOIN snowflake.dim_month m     ON m.month_key = d.month_key
            JOIN snowflake.dim_quarter q   ON q.quarter_key = m.quarter_key
            JOIN snowflake.dim_year y      ON y.year_key = q.year_key
            JOIN snowflake.dim_customer cu ON cu.customer_key = f.customer_key
            JOIN snowflake.dim_city ci     ON ci.city_key = cu.city_key
            JOIN snowflake.dim_country k   ON k.country_key = ci.country_key
            WHERE f.order_status <> 'cancelled'
            GROUP BY 1, 2, 3 ORDER BY 1, 2, 3""",
    },
    
    "Q3: топ-10 авторів за виручкою": {
        "oltp": """
            SELECT a.name AS author, a.country, SUM(oi.quantity * oi.unit_price) AS revenue
            FROM public.order_items oi
            JOIN public.orders o  ON o.order_id = oi.order_id
            JOIN public.books b   ON b.book_id = oi.book_id
            JOIN public.authors a ON a.author_id = b.author_id
            WHERE o.status <> 'cancelled'
            GROUP BY a.author_id, a.name, a.country ORDER BY 3 DESC LIMIT 10""",
        "star": """
            SELECT b.author_name AS author, b.author_country AS country, SUM(f.total_amount) AS revenue
            FROM star.fact_sales f
            JOIN star.dim_book b ON b.book_key = f.book_key
            WHERE f.order_status <> 'cancelled'
            GROUP BY b.author_name, b.author_country ORDER BY 3 DESC LIMIT 10""",
        "snowflake": """
            SELECT a.name AS author, k.country_name AS country, SUM(f.total_amount) AS revenue
            FROM snowflake.fact_sales f
            JOIN snowflake.dim_book b     ON b.book_key = f.book_key
            JOIN snowflake.dim_author a   ON a.author_key = b.author_key
            JOIN snowflake.dim_country k  ON k.country_key = a.country_key
            WHERE f.order_status <> 'cancelled'
            GROUP BY a.author_key, a.name, k.country_name ORDER BY 3 DESC LIMIT 10""",
    },
    
    "Q4: виручка за місяцями: вихідні проти буднів": {
        "oltp": """
            SELECT EXTRACT(YEAR FROM o.order_date)::INT AS year,
                   EXTRACT(MONTH FROM o.order_date)::INT AS month,
                   EXTRACT(ISODOW FROM o.order_date) IN (6, 7) AS is_weekend,
                   SUM(oi.quantity * oi.unit_price) AS revenue
            FROM public.order_items oi
            JOIN public.orders o ON o.order_id = oi.order_id
            WHERE o.status <> 'cancelled'
            GROUP BY 1, 2, 3 ORDER BY 1, 2, 3""",
        "star": """
            SELECT d.year, d.month, d.is_weekend, SUM(f.total_amount) AS revenue
            FROM star.fact_sales f
            JOIN star.dim_date d ON d.date_key = f.date_key
            WHERE f.order_status <> 'cancelled'
            GROUP BY 1, 2, 3 ORDER BY 1, 2, 3""",
        "snowflake": """
            SELECT y.year, m.month, d.is_weekend, SUM(f.total_amount) AS revenue
            FROM snowflake.fact_sales f
            JOIN snowflake.dim_date d     ON d.date_key = f.date_key
            JOIN snowflake.dim_month m    ON m.month_key = d.month_key
            JOIN snowflake.dim_quarter q  ON q.quarter_key = m.quarter_key
            JOIN snowflake.dim_year y     ON y.year_key = q.year_key
            WHERE f.order_status <> 'cancelled'
            GROUP BY 1, 2, 3 ORDER BY 1, 2, 3""",
    },
    
    # %(country)s підставляється в benchmark.py: країна з найбільшою кількістю клієнтів
    "Q5: топ-10 книг у країні з найбільшою кількістю клієнтів": {
        "oltp": """
            SELECT b.title, SUM(oi.quantity * oi.unit_price) AS revenue
            FROM public.order_items oi
            JOIN public.orders o     ON o.order_id = oi.order_id
            JOIN public.customers cu ON cu.customer_id = o.customer_id
            JOIN public.books b      ON b.book_id = oi.book_id
            WHERE o.status <> 'cancelled' AND cu.country = %(country)s
            GROUP BY b.book_id, b.title ORDER BY 2 DESC LIMIT 10""",
        "star": """
            SELECT b.title, SUM(f.total_amount) AS revenue
            FROM star.fact_sales f
            JOIN star.dim_customer cu ON cu.customer_key = f.customer_key
            JOIN star.dim_book b      ON b.book_key = f.book_key
            WHERE f.order_status <> 'cancelled' AND cu.country = %(country)s
            GROUP BY b.book_key, b.title ORDER BY 2 DESC LIMIT 10""",
        "snowflake": """
            SELECT b.title, SUM(f.total_amount) AS revenue
            FROM snowflake.fact_sales f
            JOIN snowflake.dim_customer cu ON cu.customer_key = f.customer_key
            JOIN snowflake.dim_city ci     ON ci.city_key = cu.city_key
            JOIN snowflake.dim_country k   ON k.country_key = ci.country_key
            JOIN snowflake.dim_book b      ON b.book_key = f.book_key
            WHERE f.order_status <> 'cancelled' AND k.country_name = %(country)s
            GROUP BY b.book_key, b.title ORDER BY 2 DESC LIMIT 10""",
    },
}
