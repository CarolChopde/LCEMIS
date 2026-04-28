-- 1. Users table (role‑based access)
CREATE TABLE users (
    user_id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(50) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,  -- store hashed passwords
    role ENUM('admin', 'event_manager', 'finance', 'customer') NOT NULL,
    email VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 2. Venues
CREATE TABLE venues (
    venue_id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    capacity INT NOT NULL,
    location VARCHAR(255),
    rental_cost DECIMAL(10,2)
);

-- 3. Artists
CREATE TABLE artists (
    artist_id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    genre VARCHAR(50),
    fee DECIMAL(10,2),
    contact_email VARCHAR(100)
);

-- 4. Events
CREATE TABLE events (
    event_id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(150) NOT NULL,
    event_date DATE NOT NULL,
    venue_id INT,
    budget DECIMAL(12,2),
    status ENUM('proposed', 'approved', 'cancelled', 'completed') DEFAULT 'proposed',
    created_by INT,      -- user_id who created (event_manager)
    FOREIGN KEY (venue_id) REFERENCES venues(venue_id),
    FOREIGN KEY (created_by) REFERENCES users(user_id)
);

-- 5. Many‑to‑many: Event ↔ Artists
CREATE TABLE event_artists (
    event_id INT,
    artist_id INT,
    PRIMARY KEY (event_id, artist_id),
    FOREIGN KEY (event_id) REFERENCES events(event_id),
    FOREIGN KEY (artist_id) REFERENCES artists(artist_id)
);

-- 6. Tickets (inventory per event)
CREATE TABLE tickets (
    ticket_id INT PRIMARY KEY AUTO_INCREMENT,
    event_id INT NOT NULL,
    category VARCHAR(50),      -- VIP, General, Early Bird
    price DECIMAL(10,2) NOT NULL,
    quantity_available INT NOT NULL,
    FOREIGN KEY (event_id) REFERENCES events(event_id)
);

-- 7. Bookings (purchases made by customers)
CREATE TABLE bookings (
    booking_id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT,               -- customer who booked
    event_id INT,
    booking_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    ticket_category VARCHAR(50),
    quantity INT NOT NULL,
    total_amount DECIMAL(10,2) NOT NULL,
    payment_status ENUM('pending', 'completed', 'cancelled') DEFAULT 'pending',
    FOREIGN KEY (user_id) REFERENCES users(user_id),
    FOREIGN KEY (event_id) REFERENCES events(event_id)
);

-- ========== SAMPLE DATA ==========
-- Insert sample users (passwords are plain for demo; in real use hash them)
-- Password for all sample users: "pass123"
INSERT INTO users (username, password_hash, role, email) VALUES
('admin', 'pass123', 'admin', 'admin@example.com'),
('event_mgr', 'pass123', 'event_manager', 'mgr@example.com'),
('finance', 'pass123', 'finance', 'finance@example.com'),
('john_doe', 'pass123', 'customer', 'john@example.com');

-- Venues
INSERT INTO venues (name, capacity, location, rental_cost) VALUES
('Stadium Arena', 15000, 'Downtown', 25000.00),
('Melody Hall', 3000, 'Central Park', 8000.00),
('Open Air Grounds', 25000, 'East Side', 40000.00);

-- Artists
INSERT INTO artists (name, genre, fee, contact_email) VALUES
('The Rockers', 'Rock', 12000.00, 'rockers@band.com'),
('DJ Night', 'Electronic', 7000.00, 'dj@night.com'),
('Classical Ensemble', 'Classical', 5000.00, 'classic@music.org');

-- Events (one proposed, one approved)
INSERT INTO events (name, event_date, venue_id, budget, status, created_by) VALUES
('Summer Rock Fest', '2025-07-15', 1, 75000.00, 'approved', 2),
('Classical Night', '2025-08-20', 2, 30000.00, 'proposed', 2);

-- Assign artists to events
INSERT INTO event_artists (event_id, artist_id) VALUES
(1, 1), (1, 2), (2, 3);

-- Tickets inventory
INSERT INTO tickets (event_id, category, price, quantity_available) VALUES
(1, 'VIP', 150.00, 200),
(1, 'General', 50.00, 1000),
(1, 'Early Bird', 40.00, 500),
(2, 'General', 30.00, 800);

-- Sample booking (completed)
INSERT INTO bookings (user_id, event_id, ticket_category, quantity, total_amount, payment_status) VALUES
(4, 1, 'General', 2, 100.00, 'completed');

-- 8. Vendors
CREATE TABLE IF NOT EXISTS vendors (
    vendor_id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    service_type VARCHAR(50),
    contact_email VARCHAR(100)
);

-- 9. Expenses
CREATE TABLE IF NOT EXISTS expenses (
    expense_id INT PRIMARY KEY AUTO_INCREMENT,
    event_id INT NOT NULL,
    vendor_id INT,
    description TEXT,
    amount DECIMAL(10,2) NOT NULL,
    status ENUM('pending', 'approved', 'paid') DEFAULT 'pending',
    FOREIGN KEY (event_id) REFERENCES events(event_id),
    FOREIGN KEY (vendor_id) REFERENCES vendors(vendor_id)
);

-- Sample Vendor
INSERT INTO vendors (name, service_type, contact_email) VALUES
('AudioVisual Pros', 'Equipment', 'av@pros.com'),
('Gourmet Catering', 'Catering', 'food@gourmet.com');

-- Sample Expense
INSERT INTO expenses (event_id, vendor_id, description, amount, status) VALUES
(1, 1, 'Stage and Lighting Setup', 15000.00, 'approved');
