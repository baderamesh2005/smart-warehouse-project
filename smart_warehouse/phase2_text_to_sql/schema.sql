-- ============================================================
-- PHASE 2: Data Warehouse Star Schema (MySQL)
-- Run this in MySQL Workbench against your target database.
-- ============================================================

CREATE DATABASE IF NOT EXISTS smart_warehouse;
USE smart_warehouse;

DROP TABLE IF EXISTS Fact_Sales;
DROP TABLE IF EXISTS Dim_Customer;
DROP TABLE IF EXISTS Dim_Product;
DROP TABLE IF EXISTS Dim_Region;
DROP TABLE IF EXISTS Dim_Time;

-- -----------------------------
-- Dimension: Customer
-- -----------------------------
CREATE TABLE Dim_Customer (
    customer_key INT AUTO_INCREMENT PRIMARY KEY,
    customer_name VARCHAR(150) NOT NULL
);

-- -----------------------------
-- Dimension: Product
-- -----------------------------
CREATE TABLE Dim_Product (
    product_key INT AUTO_INCREMENT PRIMARY KEY,
    product_name VARCHAR(100) NOT NULL
);

-- -----------------------------
-- Dimension: Region
-- -----------------------------
CREATE TABLE Dim_Region (
    region_key INT AUTO_INCREMENT PRIMARY KEY,
    region_name VARCHAR(50) NOT NULL
);

-- -----------------------------
-- Dimension: Time
-- -----------------------------
CREATE TABLE Dim_Time (
    time_key INT AUTO_INCREMENT PRIMARY KEY,
    full_date DATE NOT NULL,
    day INT,
    month INT,
    quarter INT,
    year INT
);

-- -----------------------------
-- Fact: Sales
-- -----------------------------
CREATE TABLE Fact_Sales (
    sales_key INT AUTO_INCREMENT PRIMARY KEY,
    transaction_id VARCHAR(20),
    customer_key INT,
    product_key INT,
    region_key INT,
    time_key INT,
    quantity INT,
    unit_price DECIMAL(12,2),
    total_amount DECIMAL(14,2),
    anomaly_flag VARCHAR(10),
    FOREIGN KEY (customer_key) REFERENCES Dim_Customer(customer_key),
    FOREIGN KEY (product_key) REFERENCES Dim_Product(product_key),
    FOREIGN KEY (region_key) REFERENCES Dim_Region(region_key),
    FOREIGN KEY (time_key) REFERENCES Dim_Time(time_key)
);

-- Helpful indexes for query performance
CREATE INDEX idx_fact_time ON Fact_Sales(time_key);
CREATE INDEX idx_fact_region ON Fact_Sales(region_key);
CREATE INDEX idx_fact_product ON Fact_Sales(product_key);
