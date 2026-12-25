
-- Create customer table
CREATE TABLE IF NOT EXISTS customers (
    tenant_id TEXT NOT NULL,
    customer_id INTEGER NOT NULL,
    customer_name TEXT NOT NULL,
    email TEXT,
    PRIMARY KEY (tenant_id, customer_id)
);

-- Create product table
CREATE TABLE IF NOT EXISTS products (
    tenant_id TEXT NOT NULL,
    product_id INTEGER NOT NULL,
    product_name TEXT NOT NULL,
    price REAL NOT NULL,
    PRIMARY KEY (tenant_id, product_id)
);

-- Create order table
CREATE TABLE IF NOT EXISTS orders (
    tenant_id TEXT NOT NULL,
    order_id INTEGER NOT NULL,
    customer_id INTEGER NOT NULL,
    product_id INTEGER,
    order_date TEXT,
    amount REAL NOT NULL,
    status TEXT,
    PRIMARY KEY (tenant_id, order_id),

    FOREIGN KEY (tenant_id, customer_id)
        REFERENCES customers(tenant_id, customer_id),

    FOREIGN KEY (tenant_id, product_id)
        REFERENCES products(tenant_id, product_id)
);
