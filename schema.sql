-- IT Helpdesk Ticketing System: schema and sample data
-- Run this whole file in MySQL Workbench (lightning icon, or Ctrl+Shift+Enter)
CREATE DATABASE IF NOT EXISTS helpdesk;
USE helpdesk;

DROP TABLE IF EXISTS ticket_history;
DROP TABLE IF EXISTS comments;
DROP TABLE IF EXISTS tickets;
DROP TABLE IF EXISTS users;

CREATE TABLE users (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(100) NOT NULL,
  email VARCHAR(100) NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL,
  role ENUM('user','agent','admin') NOT NULL DEFAULT 'user'
);

CREATE TABLE tickets (
  id INT AUTO_INCREMENT PRIMARY KEY,
  title VARCHAR(150) NOT NULL,
  description TEXT NOT NULL,
  category VARCHAR(50) NOT NULL,
  priority ENUM('Low','Medium','High') NOT NULL,
  status ENUM('Open','In Progress','Resolved','Closed') NOT NULL DEFAULT 'Open',
  created_by INT NOT NULL,
  assigned_to INT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  resolved_at DATETIME NULL,
  FOREIGN KEY (created_by) REFERENCES users(id),
  FOREIGN KEY (assigned_to) REFERENCES users(id)
) AUTO_INCREMENT = 1001;

CREATE TABLE comments (
  id INT AUTO_INCREMENT PRIMARY KEY,
  ticket_id INT NOT NULL,
  user_id INT NOT NULL,
  message TEXT NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (ticket_id) REFERENCES tickets(id),
  FOREIGN KEY (user_id) REFERENCES users(id)
);

CREATE TABLE ticket_history (
  id INT AUTO_INCREMENT PRIMARY KEY,
  ticket_id INT NOT NULL,
  changed_by INT NOT NULL,
  old_status VARCHAR(20) NULL,
  new_status VARCHAR(20) NOT NULL,
  changed_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (ticket_id) REFERENCES tickets(id),
  FOREIGN KEY (changed_by) REFERENCES users(id)
);

-- Demo logins: users = User@123, agents = Agent@123, admin = Admin@123
INSERT INTO users (id, name, email, password_hash, role) VALUES
(1, 'Tanmay Patil', 'tanmay@example.com', 'scrypt:32768:8:1$EmuemzFBbAssfHaE$65680f4a99d78482c2afce7568defacb07e24afc67109b987fb8fc56b406c74961c2178a490c326099ab58344d702f2dbc16715e1d147b217bc9d001dc4adb71', 'user'),
(2, 'Neha Kapoor', 'neha@example.com', 'scrypt:32768:8:1$EmuemzFBbAssfHaE$65680f4a99d78482c2afce7568defacb07e24afc67109b987fb8fc56b406c74961c2178a490c326099ab58344d702f2dbc16715e1d147b217bc9d001dc4adb71', 'user'),
(3, 'Priya Sharma', 'priya@example.com', 'scrypt:32768:8:1$XLRDhHXvLdtSOM4m$664150634ae6d30b5f1a4f0effa7317abf9ecda8990c1547d2dff36f88668965d517b6040e9a0cf9e75efb96f36fcf32354a8119270a0fcf7a0dcff5ca72fae4', 'agent'),
(4, 'Rahul Mehta', 'rahul@example.com', 'scrypt:32768:8:1$XLRDhHXvLdtSOM4m$664150634ae6d30b5f1a4f0effa7317abf9ecda8990c1547d2dff36f88668965d517b6040e9a0cf9e75efb96f36fcf32354a8119270a0fcf7a0dcff5ca72fae4', 'agent'),
(5, 'Amit Singh', 'amit@example.com', 'scrypt:32768:8:1$XLRDhHXvLdtSOM4m$664150634ae6d30b5f1a4f0effa7317abf9ecda8990c1547d2dff36f88668965d517b6040e9a0cf9e75efb96f36fcf32354a8119270a0fcf7a0dcff5ca72fae4', 'agent'),
(6, 'Admin', 'admin@example.com', 'scrypt:32768:8:1$VOFAQR5tTT6ygjC9$7f333eca4b6dace3e8025eb14d387eee6e3e165eada7547ef7f18711a0186c2fc88bf7d0ab894e2f19b3931ab86a289e4ba6c471503640ed65707466dc8577ed', 'admin');

INSERT INTO tickets (id, title, description, category, priority, status, created_by, assigned_to, created_at, resolved_at) VALUES
(1001, 'Software update', 'Please update the accounting software to the latest version.', 'Software', 'Low', 'Resolved', 1, 4, '2026-12-05 10:00:00', '2026-12-06 09:00:00'),
(1002, 'Login issue', 'I cannot log in to the company portal.', 'Login', 'Medium', 'In Progress', 1, 4, '2026-12-07 11:15:00', NULL),
(1003, 'System down', 'The main billing system is not responding for the whole team.', 'Server', 'High', 'In Progress', 2, 5, '2026-12-07 09:00:00', NULL),
(1004, 'Email not syncing', 'Emails are not syncing on my phone.', 'Email', 'Medium', 'In Progress', 2, 4, '2026-12-08 14:30:00', NULL),
(1005, 'Printer not working', 'The printer is not working in the office. Please check and fix it.', 'Hardware', 'High', 'Open', 1, 3, '2026-12-09 14:30:00', NULL);

INSERT INTO ticket_history (ticket_id, changed_by, old_status, new_status, changed_at) VALUES
(1001, 1, NULL, 'Open', '2026-12-05 10:00:00'),
(1001, 4, 'Open', 'In Progress', '2026-12-05 11:00:00'),
(1001, 4, 'In Progress', 'Resolved', '2026-12-06 09:00:00'),
(1002, 1, NULL, 'Open', '2026-12-07 11:15:00'),
(1002, 4, 'Open', 'In Progress', '2026-12-07 12:00:00'),
(1003, 2, NULL, 'Open', '2026-12-07 09:00:00'),
(1003, 5, 'Open', 'In Progress', '2026-12-07 09:30:00'),
(1004, 2, NULL, 'Open', '2026-12-08 14:30:00'),
(1004, 4, 'Open', 'In Progress', '2026-12-08 15:00:00'),
(1005, 1, NULL, 'Open', '2026-12-09 14:30:00');

INSERT INTO comments (ticket_id, user_id, message, created_at) VALUES
(1002, 4, 'We are checking your account settings.', '2026-12-07 12:05:00'),
(1003, 5, 'Server team is investigating. Will update shortly.', '2026-12-07 09:40:00'),
(1005, 3, 'We are looking into the issue.', '2026-12-09 15:15:00');

-- Check that everything loaded
SELECT id, title, priority, status FROM tickets;

UPDATE tickets SET created_at = NOW() - INTERVAL 1 HOUR WHERE id = 1005;
UPDATE tickets SET created_at = NOW() - INTERVAL 10 HOUR WHERE id = 1004;