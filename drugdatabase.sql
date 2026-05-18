-- Create schema for pharmacy management system
CREATE SCHEMA IF NOT EXISTS pharmacy_db;
USE pharmacy_db;

-- Table for drugs/medications
CREATE TABLE drugs (
    drug_id VARCHAR(20) PRIMARY KEY,
    drug_name VARCHAR(100) NOT NULL,
    generic_name VARCHAR(100),
    manufacturer VARCHAR(100),
    dosage_form VARCHAR(50),
    strength VARCHAR(50),
    mfg_date DATE,
    exp_date DATE,
    price DECIMAL(10,2),
    quantity INT,
    reorder_level INT,
    category VARCHAR(50),
    side_effects TEXT,
    storage_conditions TEXT,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_drug_name (drug_name),
    INDEX idx_exp_date (exp_date),
    INDEX idx_category (category)
);

-- Table for customers/patients
CREATE TABLE customers (
    customer_id VARCHAR(20) PRIMARY KEY,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    email VARCHAR(100) UNIQUE,
    phone VARCHAR(20),
    address TEXT,
    date_of_birth DATE,
    gender VARCHAR(10),
    medical_history TEXT,
    emergency_contact VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_email (email),
    INDEX idx_phone (phone)
);

-- Table for prescriptions
CREATE TABLE prescriptions (
    prescription_id VARCHAR(20) PRIMARY KEY,
    customer_id VARCHAR(20) NOT NULL,
    doctor_name VARCHAR(100),
    doctor_license VARCHAR(50),
    doctor_contact VARCHAR(20),
    prescription_date DATE,
    prescription_expiry DATE,
    status ENUM('ACTIVE', 'EXPIRED', 'CANCELLED') DEFAULT 'ACTIVE',
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
    INDEX idx_customer_id (customer_id),
    INDEX idx_prescription_date (prescription_date),
    INDEX idx_status (status)
);

-- Table for prescription drugs
CREATE TABLE prescription_drugs (
    prescription_id VARCHAR(20),
    drug_id VARCHAR(20),
    quantity INT,
    dosage TEXT,
    frequency TEXT,
    instructions TEXT,
    PRIMARY KEY (prescription_id, drug_id),
    FOREIGN KEY (prescription_id) REFERENCES prescriptions(prescription_id) ON DELETE CASCADE,
    FOREIGN KEY (drug_id) REFERENCES drugs(drug_id),
    INDEX idx_drug_id (drug_id)
);

-- Table for orders/purchases
CREATE TABLE orders (
    order_id INT AUTO_INCREMENT PRIMARY KEY,
    customer_id VARCHAR(20),
    order_date DATE,
    total_amount DECIMAL(10,2),
    payment_method ENUM('CASH', 'CARD', 'CREDIT', 'ONLINE') DEFAULT 'CASH',
    order_status ENUM('PENDING', 'PAID', 'SHIPPED', 'DELIVERED', 'CANCELLED') DEFAULT 'PENDING',
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
    INDEX idx_customer_id (customer_id),
    INDEX idx_order_date (order_date),
    INDEX idx_order_status (order_status)
);

-- Table for order items
CREATE TABLE order_items (
    order_id INT,
    drug_id VARCHAR(20),
    quantity INT,
    unit_price DECIMAL(10,2),
    PRIMARY KEY (order_id, drug_id),
    FOREIGN KEY (order_id) REFERENCES orders(order_id) ON DELETE CASCADE,
    FOREIGN KEY (drug_id) REFERENCES drugs(drug_id),
    INDEX idx_drug_id (drug_id)
);

-- Table for suppliers
CREATE TABLE suppliers (
    supplier_id VARCHAR(20) PRIMARY KEY,
    supplier_name VARCHAR(100) NOT NULL,
    contact_person VARCHAR(50),
    email VARCHAR(100),
    phone VARCHAR(20),
    address TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- Table for purchases (from suppliers)
CREATE TABLE purchases (
    purchase_id VARCHAR(20) PRIMARY KEY,
    supplier_id VARCHAR(20),
    purchase_date DATE,
    total_amount DECIMAL(10,2),
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (supplier_id) REFERENCES suppliers(supplier_id),
    INDEX idx_supplier_id (supplier_id),
    INDEX idx_purchase_date (purchase_date)
);

-- Table for purchase items
CREATE TABLE purchase_items (
    purchase_id VARCHAR(20),
    drug_id VARCHAR(20),
    quantity INT,
    unit_price DECIMAL(10,2),
    PRIMARY KEY (purchase_id, drug_id),
    FOREIGN KEY (purchase_id) REFERENCES purchases(purchase_id) ON DELETE CASCADE,
    FOREIGN KEY (drug_id) REFERENCES drugs(drug_id),
    INDEX idx_drug_id (drug_id)
);

-- Table for users (admin, staff)
CREATE TABLE users (
    user_id VARCHAR(20) PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    email VARCHAR(100) UNIQUE,
    role ENUM('ADMIN', 'STAFF') DEFAULT 'STAFF',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_username (username),
    INDEX idx_email (email)
);

-- Table for inventory logs
CREATE TABLE inventory_logs (
    log_id INT AUTO_INCREMENT PRIMARY KEY,
    drug_id VARCHAR(20),
    transaction_type ENUM('PURCHASE', 'SALE', 'ADJUSTMENT') NOT NULL,
    quantity INT,
    transaction_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (drug_id) REFERENCES drugs(drug_id),
    INDEX idx_drug_id (drug_id),
    INDEX idx_transaction_date (transaction_date)
);

-- Add triggers for inventory management
DELIMITER $$
CREATE TRIGGER update_inventory_after_order
AFTER INSERT ON order_items
FOR EACH ROW
BEGIN
    UPDATE drugs SET quantity = quantity - NEW.quantity WHERE drug_id = NEW.drug_id;
END$$

CREATE TRIGGER update_inventory_after_purchase
AFTER INSERT ON purchase_items
FOR EACH ROW
BEGIN
    UPDATE drugs SET quantity = quantity + NEW.quantity WHERE drug_id = NEW.drug_id;
END$$
DELIMITER ;
