DROP SCHEMA IF EXISTS shop CASCADE;
CREATE SCHEMA shop;
SET search_path TO shop;

CREATE TYPE order_status AS ENUM ('new', 'paid', 'shipped', 'delivered', 'cancelled');

CREATE TABLE category (
    id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name TEXT UNIQUE NOT NULL
);

CREATE TABLE customer (
    id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name TEXT NOT NULL,
    phone_number TEXT UNIQUE NOT NULL,
    email TEXT UNIQUE
);

CREATE TABLE product (
    id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name TEXT NOT NULL,
    price NUMERIC(10,2) NOT NULL CHECK (price >= 0),
    is_available BOOLEAN DEFAULT TRUE NOT NULL,
    id_category INTEGER NOT NULL,
    FOREIGN KEY (id_category) REFERENCES category(id) ON DELETE RESTRICT ON UPDATE CASCADE
);

CREATE TABLE orders (
    id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    order_date TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    status order_status DEFAULT 'new' NOT NULL,
    total NUMERIC(10,2) DEFAULT 0 NOT NULL CHECK (total >= 0),
    id_customer INTEGER NOT NULL,
    FOREIGN KEY (id_customer) REFERENCES customer(id) ON DELETE RESTRICT ON UPDATE CASCADE
);

CREATE TABLE order_item (
    id_order INTEGER NOT NULL,
    id_product INTEGER NOT NULL,
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    price NUMERIC(10,2) NOT NULL CHECK (price >= 0),
    PRIMARY KEY (id_order, id_product),
    FOREIGN KEY (id_order) REFERENCES orders(id) ON DELETE CASCADE ON UPDATE CASCADE,
    FOREIGN KEY (id_product) REFERENCES product(id) ON DELETE RESTRICT ON UPDATE CASCADE
);

CREATE TABLE feedback (
    id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    text TEXT,
    rating SMALLINT NOT NULL CHECK (rating BETWEEN 1 AND 5),
    feedback_date TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    id_customer INTEGER NOT NULL,
    id_product INTEGER NOT NULL,
    FOREIGN KEY (id_customer) REFERENCES customer(id) ON DELETE CASCADE ON UPDATE CASCADE,
    FOREIGN KEY (id_product) REFERENCES product(id) ON DELETE CASCADE ON UPDATE CASCADE
);

INSERT INTO category (name) VALUES 
    ('Смартфоны'),
    ('Ноутбуки'),
    ('Аудио'),
    ('Телевизоры'),
    ('Аксессуары'),
    ('Утюги');

INSERT INTO customer (name, phone_number, email) VALUES 
    ('        Иванов Максим        ', '+79115550101', 'maxim@example.com'),
    ('Петрова Анна', '+79115550102', 'anna@example.com'),
    ('Сидоров Игорь', '+79115550103', NULL),
    ('Кузнецова Ольга', '+79115550104', 'olga@example.com'),
    ('Кесемесев Джамшут', '+79451234564', NULL);

INSERT INTO product (name, price, is_available, id_category) VALUES 
    ('Смартфон Redmi Note 13', 19990, TRUE, 1),
    ('Ноутбук MacBook Air 13', 129990, TRUE, 2),
    ('Наушники Tune 510BT', 4990, TRUE, 3),
    ('Телевизор 55" QLED', 64990, TRUE, 4),
    ('Чехол для смартфона', 990, TRUE, 5),
    ('Карта памяти 128 ГБ', 1490, FALSE, 5),
    ('Утюг Samsung', 1990, TRUE, 6);   

INSERT INTO shop.orders (order_date, status, total, id_customer) VALUES
    ('2026-01-05 10:15:00', 'delivered', 19990, 1),
    ('2026-01-18 14:30:00', 'delivered', 4990, 2),
    ('2026-01-27 09:05:00', 'cancelled', 64990, 3),
    ('2026-02-03 16:45:00', 'delivered', 129990, 4),
    ('2026-02-14 12:00:00', 'delivered', 990, 1),
    ('2026-02-22 18:20:00', 'paid', 24970, 2),
    ('2026-03-02 11:10:00', 'delivered', 1490, 3),
    ('2026-03-11 13:55:00', 'cancelled', 4990, 4),
    ('2026-03-25 08:40:00', 'delivered', 64990, 1),
    ('2026-04-04 15:25:00', 'shipped', 19990, 2),
    ('2026-04-13 10:50:00', 'delivered', 5980, 3),
    ('2026-04-29 17:35:00', 'delivered', 129990, 4),
    ('2026-05-06 09:20:00', 'paid', 2480, 1),
    ('2026-05-17 19:00:00', 'delivered', 69980, 2),
    ('2026-05-30 12:45:00', 'cancelled', 990, 3),
    ('2026-06-08 14:10:00', 'delivered', 19990, 4),
    ('2026-06-19 11:30:00', 'new', 4990, 1),
    ('2026-06-26 16:05:00', 'delivered', 134980, 2),
    ('2026-07-03 10:00:00', 'shipped', 64990, 3),
    ('2026-07-15 13:15:00', 'delivered', 1490, 4),
    ('2026-07-28 18:40:00', 'paid', 21970, 1),
    ('2026-08-07 09:55:00', 'delivered', 9980, 2),
    ('2026-08-16 15:00:00', 'cancelled', 129990, 3),
    ('2026-08-31 12:20:00', 'delivered', 3560, 4),
    ('2026-09-09 10:35:00', 'new', 19990, 1),
    ('2026-09-21 17:50:00', 'delivered', 54990, 2),
    ('2026-10-02 08:25:00', 'paid', 4990, 3),
    ('2026-10-12 14:45:00', 'shipped', 35980, 4),
    ('2026-10-20 11:05:00', 'delivered', 990, 1);

INSERT INTO order_item (id_order, id_product, quantity, price) VALUES 
    (1, 1, 1, 19990),
    (1, 5, 2, 990),
    (2, 2, 1, 129990),
    (2, 3, 1, 4990),
    (3, 4, 1, 64990),
    (4, 6, 1, 1490),
    (4, 5, 1, 990),
    (5, 3, 2, 4990),
    (6, 2, 1, 129990),
    (7, 5, 3, 990),
    (7, 6, 1, 1490),
    (8, 5, 1, 990),
    (8, 4, 1, 64990);

INSERT INTO feedback (text, rating, id_customer, id_product) VALUES 
    ('Хороший смартфон, камера радует', 5, 1, 1),
    ('Чехлом доволен', 4, 1, 5),
    ('Ноутбук отличный, быстрый', 5, 2, 2),
    ('Наушники звучат хорошо', 4, 2, 3),
    ('Бюджетные, но неплохие', 4, 2, 3),
    ('Ноутбук немного шумит под нагрузкой', 3, 2, 2),
    ('Удобный кабель и быстрая зарядка', 5, 3, 5),
    ('Чехол держит форму долго', 5, 4, 5);

-- лаба 4

-- 1, 2
SELECT name AS product_name,
    price AS product_price
FROM shop.product
WHERE is_available
    AND price BETWEEN 1000 AND 70000
    AND id_category IN (1, 3, 4)
    AND NOT name LIKE '%Redmi%'
ORDER BY price DESC;

-- 3
SELECT id_customer AS customer,
    COUNT(*) AS orders_count,
    SUM(total) AS total_spent,
    AVG(total) AS average_sum
FROM shop.orders
WHERE status != 'cancelled'
GROUP BY id_customer
HAVING COUNT(*) >= 2;

-- 4 example 1
SELECT UPPER(name) AS name_upper,
    LOWER(email) AS email_lower,
    SUBSTRING(phone_number FROM 3 FOR 3) AS three_nums_after_7,
    POSITION('@' in email) AS at_position
FROM shop.customer;

-- 4 example 2
SELECT CONCAT(name,' ' , email) AS name_and_email,
    name || email AS name_and_email_2, -- а здесь у сидорова будет NULL
    REPLACE(email, '@', '~~~') AS email_replaced,
    name LIKE 'Пе%' AS name_ПЕ_like,
    name ILIKE 'си%' AS name_СИ_ilike -- как like, но не зависит от регистра
FROM shop.customer;

-- 5, 6
SELECT id,
    order_date,
    AGE(order_date) AS passed_time,
    DATE_TRUNC('month', order_date) AS order_month,
    EXTRACT(DAY FROM order_date) AS order_year
FROM shop.orders
ORDER BY order_date ASC
LIMIT 10 OFFSET 5;


-- лаба 5
-- 2 inner join
SELECT c.name AS customer_name, 
    o.id AS order_id, 
    o.total AS order_total
FROM shop.customer c
JOIN shop.orders o ON o.id_customer = c.id;

-- 3 left join
SELECT o.id AS order_id,
    oi.id_product AS item_product_id
FROM shop.orders o
LEFT JOIN shop.order_item oi ON oi.id_order = o.id;

-- 3 right join
SELECT o.id AS order_id,
    oi.id_product AS item_product_id
FROM shop.order_item oi
RIGHT JOIN shop.orders o ON oi.id_order = o.id;

--  ^^^ два верхних запроса эквивалентны

-- 4 full join
SELECT c.name AS category_name,
    p.name AS product_name
FROM shop.category c
FULL JOIN shop.product p ON p.id_category = c.id;

-- 5
SELECT cu.name AS customer_name,
    o.id AS order_id,
    p.name AS product_name,
    oi.quantity AS item_quantity
FROM shop.customer cu
JOIN shop.orders o      ON o.id_customer = cu.id
JOIN shop.order_item oi ON oi.id_order = o.id
JOIN shop.product p     ON p.id = oi.id_product;

-- 6 без соединения
SELECT id_customer AS customer_id,
    SUM(total) AS orders_total
FROM shop.orders
GROUP BY id_customer;

-- 6 после соединения
-- часть заказов без позиции пропали
SELECT o.id_customer AS customer_id,
    SUM(o.total) AS joined_total
FROM shop.orders o
JOIN shop.order_item oi ON oi.id_order = o.id
GROUP BY o.id_customer;

-- 7
SELECT id_customer,
    COUNT(*) AS pairs_count
FROM shop.orders
JOIN shop.feedback USING (id_customer)
GROUP BY id_customer; 


-- лаба 6

-- 1-2. UNION ALL
SELECT id_customer AS customer_id, 'order' AS source
FROM shop.orders
UNION ALL
SELECT id_customer, 'feedback'
FROM shop.feedback;

-- 1-2. UNION: те же выборки, дубликаты убираются
SELECT id_customer AS customer_id
FROM shop.orders
UNION
SELECT id_customer
FROM shop.feedback;

-- 3. ORDER BY 
SELECT id_customer AS customer_id
FROM shop.orders
UNION
SELECT id_customer
FROM shop.feedback
ORDER BY customer_id DESC;

-- 4. Приведение типов
SELECT name AS title,
    'товар' AS kind,
    price::text AS info
FROM shop.product
UNION ALL
SELECT name,
    'клиент',
    phone_number
FROM shop.customer
ORDER BY kind, title;

-- 5a. INTERSECT
SELECT id_product AS product_id FROM shop.order_item
INTERSECT
SELECT id_product FROM shop.feedback
ORDER BY product_id;

-- 5b. EXCEPT
SELECT id AS product_id FROM shop.product
EXCEPT
SELECT id_product FROM shop.feedback
ORDER BY product_id;


-- лаба 7

-- 1. Подзапрос в SELECT
SELECT c.name AS customer_name,
       (SELECT COUNT(*) FROM shop.orders o
        WHERE o.id_customer = c.id) AS orders_count
FROM shop.customer c;

-- 2. Подзапрос в FROM
SELECT c.name AS customer_name, s.orders_count, s.total_spent
FROM shop.customer c
JOIN (SELECT id_customer,
             COUNT(*) AS orders_count,
             SUM(total) AS total_spent
      FROM shop.orders
      WHERE status <> 'cancelled'
      GROUP BY id_customer) AS s ON s.id_customer = c.id;

-- 3. Подзапрос в WHERE
SELECT p.name AS product_name
FROM shop.product p
WHERE NOT EXISTS (SELECT 1 FROM shop.feedback f
                  WHERE f.id_product = p.id);

-- 4. Коррелированный подзапрос
SELECT o.id AS order_id, o.id_customer AS customer_id, o.total AS order_total
FROM shop.orders o
WHERE o.total > (SELECT AVG(o2.total) FROM shop.orders o2
                 WHERE o2.id_customer = o.id_customer);

-- 5. То же, что в 3, через JOIN
SELECT p.name AS product_name
FROM shop.product p
LEFT JOIN shop.feedback f ON f.id_product = p.id
WHERE f.id IS NULL;



-- лаба 8

-- 1. Мягкое удаление клиента
ALTER TABLE shop.customer
ADD COLUMN IF NOT EXISTS is_deleted BOOLEAN NOT NULL DEFAULT FALSE;

UPDATE shop.customer
SET is_deleted = TRUE
WHERE id = 1;

-- 2. VIEW: только активные клиенты
CREATE OR REPLACE VIEW shop.availablecustomer AS
SELECT *
FROM shop.customer
WHERE is_deleted = FALSE;

SELECT * FROM shop.availablecustomer;

-- Проверка количества клиентов
SELECT
    (SELECT COUNT(*) FROM shop.customer) AS all_customers,
    (SELECT COUNT(*) FROM shop.availablecustomer) AS active_customers;

-- 3. MATERIALIZED VIEW: товары и их покупатели
DROP MATERIALIZED VIEW IF EXISTS shop.client_to_product;

CREATE MATERIALIZED VIEW shop.client_to_product AS
SELECT
    c.name AS customer,
    p.name AS product,
    oi.quantity,
    oi.price * oi.quantity AS total_price,
    o.status
FROM shop.orders o
JOIN shop.customer c ON c.id = o.id_customer
JOIN shop.order_item oi ON oi.id_order = o.id
JOIN shop.product p ON p.id = oi.id_product;

SELECT * FROM shop.client_to_product;

-- 4. Обновление материализованного представления
BEGIN;

INSERT INTO shop.order_item (id_order, id_product, quantity, price)
VALUES (1, 3, 1, 4990);

SELECT * FROM shop.client_to_product; -- старые данные

REFRESH MATERIALIZED VIEW shop.client_to_product;

SELECT * FROM shop.client_to_product; -- обновлённые данные

ROLLBACK;

-- 5. Возвращаем клиента
UPDATE shop.customer
SET is_deleted = FALSE
WHERE id = 1;



-- лаба 9

-- Журнал смены статусов
CREATE TABLE IF NOT EXISTS shop.order_status_log (
    id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_order INT NOT NULL,
    old_status shop.order_status,
    new_status shop.order_status,
    changed_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Правило 1: запрет недоступного товара в заказе
CREATE OR REPLACE FUNCTION shop.trg_check_product_available() RETURNS TRIGGER
LANGUAGE plpgsql AS $$
BEGIN
    IF NOT (SELECT is_available 
            FROM shop.product 
            WHERE id = NEW.id_product) THEN
        RAISE EXCEPTION 'Товар % недоступен для заказа', NEW.id_product;
    END IF;
    RETURN NEW;
END; $$;

DROP TRIGGER IF EXISTS order_item_check_available ON shop.order_item;
CREATE TRIGGER order_item_check_available
    BEFORE INSERT OR UPDATE OF id_product ON shop.order_item
    FOR EACH ROW EXECUTE FUNCTION shop.trg_check_product_available();

-- Правило 2: журнал смены статуса (OLD и NEW)
CREATE OR REPLACE FUNCTION shop.trg_log_order_status() RETURNS TRIGGER
LANGUAGE plpgsql AS $$
BEGIN
    INSERT INTO shop.order_status_log (id_order, old_status, new_status)
    VALUES (NEW.id, OLD.status, NEW.status);
    RETURN NULL;
END; $$;

DROP TRIGGER IF EXISTS orders_log_status ON shop.orders;
CREATE TRIGGER orders_log_status
    AFTER UPDATE OF status ON shop.orders
    FOR EACH ROW
    WHEN (OLD.status IS DISTINCT FROM NEW.status)
    EXECUTE FUNCTION shop.trg_log_order_status();

-- Тест 1: недоступный товар 6 должен быть отклонён
DO $$
BEGIN
    INSERT INTO shop.order_item (id_order, id_product, quantity, price) VALUES (1, 6, 1, 1490);
    RAISE NOTICE 'ОШИБКА ТЕСТА: вставка прошла';
EXCEPTION WHEN raise_exception THEN
    RAISE NOTICE 'OK, отказ: %', SQLERRM;
END $$;

-- Тест 2: доступный товар 3 добавляется без ошибок
BEGIN;
    INSERT INTO shop.order_item (id_order, id_product, quantity, price) VALUES (1, 3, 1, 4990);
    SELECT * FROM shop.order_item WHERE id_order = 1;
ROLLBACK;

-- Тест 3: смена статуса попадает в журнал (затем откат)
BEGIN;
    UPDATE shop.orders SET status = 'paid' WHERE id = 1;    -- было delivered
    SELECT id_order, old_status, new_status FROM shop.order_status_log;
    UPDATE shop.orders SET total = total WHERE id = 1;      -- статус не менялся: записи нет
ROLLBACK;


-- лаба 10

-- 1. Функция определения уровня клиента
CREATE OR REPLACE FUNCTION shop.customer_level(p_customer_id INT)
RETURNS TEXT
LANGUAGE plpgsql STABLE AS $$
DECLARE
    v_total NUMERIC;
BEGIN
    -- Проверяем существование клиента
    IF NOT EXISTS (
        SELECT 1 FROM shop.customer
        WHERE id = p_customer_id
    ) THEN
        RAISE EXCEPTION 'Клиент % не найден', p_customer_id;
    END IF;

    -- Считаем сумму всех неотменённых заказов
    SELECT COALESCE(SUM(total), 0) INTO v_total
    FROM shop.orders
    WHERE id_customer = p_customer_id
      AND status <> 'cancelled';

    -- Определяем уровень клиента
    RETURN CASE
        WHEN v_total >= 300000 THEN 'gold'
        WHEN v_total >= 100000 THEN 'silver'
        ELSE 'basic'
    END;
END;
$$;


-- 2. Проверка функции

SELECT id,
       name,
       shop.customer_level(id) AS level
FROM shop.customer
ORDER BY id;

-- 3. Процедура отмены заказа

CREATE OR REPLACE PROCEDURE shop.cancel_order(
    IN p_order_id INT,
    OUT p_result TEXT
)
LANGUAGE plpgsql AS $$
DECLARE
    v_status shop.order_status;
BEGIN
    -- Получаем текущий статус заказа
    SELECT status INTO v_status
    FROM shop.orders
    WHERE id = p_order_id;

    -- Проверяем существование заказа
    IF NOT FOUND THEN
        RAISE EXCEPTION 'Заказ % не найден', p_order_id;
    END IF;

    -- Проверяем возможность отмены
    IF v_status IN ('shipped', 'delivered') THEN
        RAISE EXCEPTION 'Заказ % уже в статусе %, отмена невозможна',
            p_order_id, v_status;
    END IF;

    -- Отменяем заказ
    UPDATE shop.orders
    SET status = 'cancelled'
    WHERE id = p_order_id;

    -- Формируем результат
    p_result := format('Заказ %s отменён (был: %s)',
                       p_order_id, v_status);

EXCEPTION WHEN raise_exception THEN
    p_result := 'ОШИБКА: ' || SQLERRM;
END;
$$;


-- 4. Проверка процедуры

BEGIN;

-- Заказ 1 уже доставлен: отмена невозможна
CALL shop.cancel_order(1, NULL);

-- Заказ 17 новый: отмена успешна
CALL shop.cancel_order(17, NULL);

-- Заказа 999 не существует
CALL shop.cancel_order(999, NULL);

-- Проверяем результат отмены
SELECT id, status
FROM shop.orders
WHERE id = 17;

-- Отменяем тестовые изменения
ROLLBACK;

-- Проверяем, что заказ вернулся к исходному статусу
SELECT id, status
FROM shop.orders
WHERE id = 17;