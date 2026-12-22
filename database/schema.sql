-- 1. USERS TABLE
CREATE TABLE users (
    user_id NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    username VARCHAR2(50) UNIQUE NOT NULL,
    password_hash VARCHAR2(64) NOT NULL,
    salt VARCHAR2(32) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 2. CATEGORIES TABLE
CREATE TABLE categories (
    category_id NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id NUMBER NOT NULL,
    category_name VARCHAR2(50) NOT NULL,
    monthly_budget NUMBER(10,2) DEFAULT 0,
    CONSTRAINT fk_category_user
        FOREIGN KEY (user_id) REFERENCES users(user_id),
    CONSTRAINT uq_user_category
        UNIQUE (user_id, category_name)
);

-- 3. TRANSACTIONS TABLE
CREATE TABLE transactions (
    transaction_id NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id NUMBER NOT NULL,
    category_id NUMBER NOT NULL,
    amount NUMBER(10,2) NOT NULL,
    description VARCHAR2(200),
    transaction_date DATE DEFAULT SYSDATE,
    CONSTRAINT fk_transaction_user
        FOREIGN KEY (user_id) REFERENCES users(user_id),
    CONSTRAINT fk_transaction_category
        FOREIGN KEY (category_id) REFERENCES categories(category_id),
    CONSTRAINT chk_transaction_amount CHECK (amount > 0)
);

-- 4. SPEND ALERTS TABLE
CREATE TABLE spend_alerts (
    alert_id NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id NUMBER NOT NULL,
    transaction_id NUMBER NOT NULL,
    alert_message VARCHAR2(300),
    is_read NUMBER(1) DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_alert_user
        FOREIGN KEY (user_id) REFERENCES users(user_id),
    CONSTRAINT fk_alert_transaction
        FOREIGN KEY (transaction_id) REFERENCES transactions(transaction_id)
);

-- INDEX
CREATE INDEX idx_tx_user_date
ON transactions(user_id, transaction_date);


CREATE OR REPLACE TRIGGER trg_high_spend_alert
AFTER INSERT ON transactions
FOR EACH ROW
WHEN (NEW.amount >= 10000)
BEGIN
    INSERT INTO spend_alerts (
        user_id,
        transaction_id,
        alert_message,
        is_read
    )
    VALUES (
        :NEW.user_id,
        :NEW.transaction_id,
        'High spending alert! You added an expense of Rs. ' || :NEW.amount,
        0
    );
END;
/

DELETE FROM categories
WHERE LOWER(category_name) = 'others';

COMMIT;
