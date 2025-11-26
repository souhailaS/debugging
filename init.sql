CREATE DATABASE IF NOT EXISTS ecommerce;

CREATE USER IF NOT EXISTS 'ecommerce_user'@'localhost' IDENTIFIED BY 'ecommerce_pass';
CREATE USER IF NOT EXISTS 'ecommerce_user'@'%' IDENTIFIED BY 'ecommerce_pass';

GRANT ALL PRIVILEGES ON ecommerce.* TO 'ecommerce_user'@'localhost';
GRANT ALL PRIVILEGES ON ecommerce.* TO 'ecommerce_user'@'%';

FLUSH PRIVILEGES;

USE ecommerce;

CREATE TABLE IF NOT EXISTS users (
    id VARCHAR(50) PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS products (
    id VARCHAR(50) PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    price DECIMAL(10, 2) NOT NULL,
    discount_percent DECIMAL(5, 2) DEFAULT 0,
    stock INT DEFAULT 0,
    reserved INT DEFAULT 0,
    image_url VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS orders (
    id VARCHAR(50) PRIMARY KEY,
    user_id VARCHAR(50) NOT NULL,
    product_id VARCHAR(50) NOT NULL,
    quantity INT NOT NULL,
    subtotal DECIMAL(10, 2) NOT NULL,
    discount DECIMAL(10, 2) DEFAULT 0,
    total DECIMAL(10, 2) NOT NULL,
    status VARCHAR(20) DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (product_id) REFERENCES products(id)
);

CREATE TABLE IF NOT EXISTS payments (
    id VARCHAR(50) PRIMARY KEY,
    order_id VARCHAR(50) NOT NULL,
    amount DECIMAL(10, 2) NOT NULL,
    transaction_number INT,
    status VARCHAR(20) DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (order_id) REFERENCES orders(id)
);

CREATE TABLE IF NOT EXISTS notifications (
    id VARCHAR(50) PRIMARY KEY,
    user_id VARCHAR(50) NOT NULL,
    message TEXT NOT NULL,
    status VARCHAR(20) DEFAULT 'sent',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

CREATE TABLE IF NOT EXISTS discount_codes (
    code VARCHAR(50) PRIMARY KEY,
    discount_percent DECIMAL(5, 2) NOT NULL,
    description VARCHAR(255),
    active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS used_discount_codes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id VARCHAR(50) NOT NULL,
    code VARCHAR(50) NOT NULL,
    used_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (code) REFERENCES discount_codes(code),
    UNIQUE KEY unique_user_code (user_id, code)
);

INSERT INTO users (id, name, email) VALUES
('user1', 'User One', 'user1@example.com'),
('user2', 'User Two', 'user2@example.com'),
('user3', 'User Three', 'user3@example.com'),
('user4', 'User Four', 'user4@example.com'),
('user5', 'User Five', 'user5@example.com'),
('user6', 'User Six', 'user6@example.com'),
('user7', 'User Seven', 'user7@example.com'),
('user8', 'User Eight', 'user8@example.com'),
('user9', 'User Nine', 'user9@example.com'),
('user10', 'User Ten', 'user10@example.com'),
('user11', 'User Eleven', 'user11@example.com'),
('user12', 'User Twelve', 'user12@example.com'),
('user13', 'User Thirteen', 'user13@example.com'),
('user14', 'User Fourteen', 'user14@example.com'),
('user15', 'User Fifteen', 'user15@example.com'),
('user16', 'User Sixteen', 'user16@example.com'),
('user17', 'User Seventeen', 'user17@example.com'),
('user18', 'User Eighteen', 'user18@example.com'),
('user19', 'User Nineteen', 'user19@example.com'),
('user20', 'User Twenty', 'user20@example.com'),
('user21', 'User TwentyOne', 'user21@example.com'),
('user22', 'User TwentyTwo', 'user22@example.com'),
('user23', 'User TwentyThree', 'user23@example.com'),
('user24', 'User TwentyFour', 'user24@example.com'),
('user25', 'User TwentyFive', 'user25@example.com'),
('user26', 'User TwentySix', 'user26@example.com'),
('user27', 'User TwentySeven', 'user27@example.com'),
('user28', 'User TwentyEight', 'user28@example.com'),
('user29', 'User TwentyNine', 'user29@example.com'),
('user30', 'User Thirty', 'user30@example.com'),
('user31', 'User ThirtyOne', 'user31@example.com'),
('user32', 'User ThirtyTwo', 'user32@example.com'),
('user33', 'User ThirtyThree', 'user33@example.com'),
('user34', 'User ThirtyFour', 'user34@example.com'),
('user35', 'User ThirtyFive', 'user35@example.com'),
('user36', 'User ThirtySix', 'user36@example.com'),
('user37', 'User ThirtySeven', 'user37@example.com'),
('user38', 'User ThirtyEight', 'user38@example.com'),
('user39', 'User ThirtyNine', 'user39@example.com'),
('user40', 'User Forty', 'user40@example.com'),
('user41', 'User FortyOne', 'user41@example.com'),
('user42', 'User FortyTwo', 'user42@example.com'),
('user43', 'User FortyThree', 'user43@example.com'),
('user44', 'User FortyFour', 'user44@example.com'),
('user45', 'User FortyFive', 'user45@example.com'),
('user46', 'User FortySix', 'user46@example.com'),
('user47', 'User FortySeven', 'user47@example.com'),
('user48', 'User FortyEight', 'user48@example.com'),
('user49', 'User FortyNine', 'user49@example.com'),
('user50', 'User Fifty', 'user50@example.com'),
('user51', 'User FiftyOne', 'user51@example.com'),
('user52', 'User FiftyTwo', 'user52@example.com'),
('user53', 'User FiftyThree', 'user53@example.com'),
('user54', 'User FiftyFour', 'user54@example.com'),
('user55', 'User FiftyFive', 'user55@example.com'),
('user56', 'User FiftySix', 'user56@example.com'),
('user57', 'User FiftySeven', 'user57@example.com'),
('user58', 'User FiftyEight', 'user58@example.com'),
('user59', 'User FiftyNine', 'user59@example.com'),
('user60', 'User Sixty', 'user60@example.com'),
('user61', 'User SixtyOne', 'user61@example.com'),
('user62', 'User SixtyTwo', 'user62@example.com'),
('user63', 'User SixtyThree', 'user63@example.com'),
('user64', 'User SixtyFour', 'user64@example.com'),
('user65', 'User SixtyFive', 'user65@example.com'),
('user66', 'User SixtySix', 'user66@example.com'),
('user67', 'User SixtySeven', 'user67@example.com'),
('user68', 'User SixtyEight', 'user68@example.com'),
('user69', 'User SixtyNine', 'user69@example.com'),
('user70', 'User Seventy', 'user70@example.com'),
('user71', 'User SeventyOne', 'user71@example.com'),
('user72', 'User SeventyTwo', 'user72@example.com'),
('user73', 'User SeventyThree', 'user73@example.com'),
('user74', 'User SeventyFour', 'user74@example.com'),
('user75', 'User SeventyFive', 'user75@example.com'),
('user76', 'User SeventySix', 'user76@example.com'),
('user77', 'User SeventySeven', 'user77@example.com'),
('user78', 'User SeventyEight', 'user78@example.com'),
('user79', 'User SeventyNine', 'user79@example.com'),
('user80', 'User Eighty', 'user80@example.com'),
('user81', 'User EightyOne', 'user81@example.com'),
('user82', 'User EightyTwo', 'user82@example.com'),
('user83', 'User EightyThree', 'user83@example.com'),
('user84', 'User EightyFour', 'user84@example.com'),
('user85', 'User EightyFive', 'user85@example.com'),
('user86', 'User EightySix', 'user86@example.com'),
('user87', 'User EightySeven', 'user87@example.com'),
('user88', 'User EightyEight', 'user88@example.com'),
('user89', 'User EightyNine', 'user89@example.com'),
('user90', 'User Ninety', 'user90@example.com'),
('user91', 'User NinetyOne', 'user91@example.com'),
('user92', 'User NinetyTwo', 'user92@example.com'),
('user93', 'User NinetyThree', 'user93@example.com'),
('user94', 'User NinetyFour', 'user94@example.com'),
('user95', 'User NinetyFive', 'user95@example.com'),
('user96', 'User NinetySix', 'user96@example.com'),
('user97', 'User NinetySeven', 'user97@example.com'),
('user98', 'User NinetyEight', 'user98@example.com'),
('user99', 'User NinetyNine', 'user99@example.com'),
('user100', 'User OneHundred', 'user100@example.com');

INSERT INTO discount_codes (code, discount_percent, description, active) VALUES
('SAVE10', 10.00, '10% off your order', TRUE),
('SAVE20', 20.00, '20% off your order', TRUE),
('WELCOME', 15.00, 'Welcome discount 15%', TRUE),
('FREESHIP', 5.00, 'Free shipping 5% off', TRUE);

INSERT INTO products (id, name, description, price, discount_percent, stock, reserved, image_url) VALUES
('prod001', 'Kawaii Cat Mug', NULL, 89.99, 20.00, 8, 0, '/images/cat.png'),
('prod002', 'Happy Donut Mug', NULL, 79.99, 0.00, 15, 0, '/images/donnut.png'),
('prod003', 'Toilet Bowl Mug', NULL, 149.99, 40.00, 5, 0, '/images/wc.png'),
('prod004', 'Smiley Snail Mug', NULL, 99.99, 0.00, 3, 3, '/images/snail.png'),
('prod005', 'Playful Cat Mug 2', NULL, 79.99, 15.00, 10, 0, '/images/cat2.png'),
('prod006', 'Donut Delight Mug', NULL, 69.99, 10.00, 12, 0, '/images/donnut2.png'),
('prod007', 'High Moody Mug', NULL, 119.99, 0.00, 7, 0, '/images/high-moody.png');
