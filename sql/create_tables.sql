-- Drop old tables if they exist
DROP TABLE IF EXISTS invoices CASCADE;
DROP TABLE IF EXISTS products CASCADE;
DROP TABLE IF EXISTS customers CASCADE;

-- Customers table
CREATE TABLE customers (
    customerid INTEGER PRIMARY KEY,
    country VARCHAR(100)
);

-- Products table
CREATE TABLE products (
    stockcode VARCHAR(20) PRIMARY KEY,
    description TEXT
);

-- Invoices table
CREATE TABLE invoices (
    invoiceno VARCHAR(20),
    stockcode VARCHAR(20),
    quantity INTEGER,
    invoicedate TIMESTAMP,
    price NUMERIC(10, 2),
    customerid INTEGER REFERENCES customers(customerid) ON DELETE CASCADE,
    country VARCHAR(100),
    FOREIGN KEY (stockcode) REFERENCES products(stockcode) ON DELETE CASCADE
);
