CREATE DATABASE IF NOT EXISTS railway_ticket DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE railway_ticket;

DROP TABLE IF EXISTS operation_log;
DROP TABLE IF EXISTS ticket_order;
DROP TABLE IF EXISTS passenger;
DROP TABLE IF EXISTS ticket_inventory;
DROP TABLE IF EXISTS train_station;
DROP TABLE IF EXISTS train;
DROP TABLE IF EXISTS seat_type;
DROP TABLE IF EXISTS station;
DROP TABLE IF EXISTS user;

CREATE TABLE user (
    id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(50) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    real_name VARCHAR(50) NOT NULL,
    phone VARCHAR(20) NOT NULL,
    id_card VARCHAR(30),
    role VARCHAR(20) NOT NULL DEFAULT 'user',
    status VARCHAR(20) NOT NULL DEFAULT 'normal',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE station (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(80) NOT NULL UNIQUE,
    city VARCHAR(80) NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'enabled'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE seat_type (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(50) NOT NULL UNIQUE,
    description VARCHAR(200)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE train (
    id INT PRIMARY KEY AUTO_INCREMENT,
    train_no VARCHAR(30) NOT NULL UNIQUE,
    train_type VARCHAR(20) NOT NULL DEFAULT '高铁',
    start_station_id INT NOT NULL,
    end_station_id INT NOT NULL,
    depart_time TIME NOT NULL,
    arrive_time TIME NOT NULL,
    duration VARCHAR(30) NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'enabled',
    CONSTRAINT fk_train_start_station FOREIGN KEY (start_station_id) REFERENCES station(id),
    CONSTRAINT fk_train_end_station FOREIGN KEY (end_station_id) REFERENCES station(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE train_station (
    id INT PRIMARY KEY AUTO_INCREMENT,
    train_id INT NOT NULL,
    station_id INT NOT NULL,
    sequence_no INT NOT NULL,
    arrive_time TIME,
    depart_time TIME,
    stop_minutes INT NOT NULL DEFAULT 0,
    CONSTRAINT fk_train_station_train FOREIGN KEY (train_id) REFERENCES train(id) ON DELETE CASCADE,
    CONSTRAINT fk_train_station_station FOREIGN KEY (station_id) REFERENCES station(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE ticket_inventory (
    id INT PRIMARY KEY AUTO_INCREMENT,
    train_id INT NOT NULL,
    seat_type_id INT NOT NULL,
    travel_date DATE NOT NULL,
    price DECIMAL(10, 2) NOT NULL,
    total_count INT NOT NULL DEFAULT 0,
    remaining_count INT NOT NULL DEFAULT 0,
    CONSTRAINT fk_inventory_train FOREIGN KEY (train_id) REFERENCES train(id) ON DELETE CASCADE,
    CONSTRAINT fk_inventory_seat FOREIGN KEY (seat_type_id) REFERENCES seat_type(id),
    UNIQUE KEY uk_inventory (train_id, seat_type_id, travel_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE passenger (
    id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL,
    name VARCHAR(50) NOT NULL,
    id_card VARCHAR(30) NOT NULL,
    phone VARCHAR(20) NOT NULL,
    CONSTRAINT fk_passenger_user FOREIGN KEY (user_id) REFERENCES user(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE ticket_order (
    id INT PRIMARY KEY AUTO_INCREMENT,
    order_no VARCHAR(40) NOT NULL UNIQUE,
    user_id INT NOT NULL,
    passenger_id INT NOT NULL,
    train_id INT NOT NULL,
    inventory_id INT NOT NULL,
    travel_date DATE NOT NULL,
    from_station_id INT NOT NULL,
    to_station_id INT NOT NULL,
    seat_type_id INT NOT NULL,
    price DECIMAL(10, 2) NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT '已支付',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_order_user FOREIGN KEY (user_id) REFERENCES user(id),
    CONSTRAINT fk_order_passenger FOREIGN KEY (passenger_id) REFERENCES passenger(id),
    CONSTRAINT fk_order_train FOREIGN KEY (train_id) REFERENCES train(id),
    CONSTRAINT fk_order_inventory FOREIGN KEY (inventory_id) REFERENCES ticket_inventory(id),
    CONSTRAINT fk_order_from FOREIGN KEY (from_station_id) REFERENCES station(id),
    CONSTRAINT fk_order_to FOREIGN KEY (to_station_id) REFERENCES station(id),
    CONSTRAINT fk_order_seat FOREIGN KEY (seat_type_id) REFERENCES seat_type(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE operation_log (
    id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT,
    action VARCHAR(80) NOT NULL,
    detail VARCHAR(255),
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

INSERT INTO user (username, password_hash, real_name, phone, id_card, role, status) VALUES
('admin', 'scrypt:32768:8:1$8tq9PEWceu1SAwQz$5d4aefe3800917bc9d8e27d1a63754a6dea79ddc8a1ee0cbc007eb8cda4bd839c6df59167c9887fc0ac07ea2a28ce4c96d9c0539011c0494292545d662c53b8e', '系统管理员', '13800000000', NULL, 'admin', 'normal'),
('user', 'scrypt:32768:8:1$7A2iFyucplIIRmvx$11a7e27468e2d6b81772706f17e57fe4099b78ab69f22b25fad482b3aa3867469418c8350eea9d0e6f03bdd8c1430c30089bf9350e648aa1efdfa5ea7dd8a868', '张三', '13900000000', '110101200001010011', 'user', 'normal');

INSERT INTO station (name, city, status) VALUES
('北京南', '北京', 'enabled'),
('上海虹桥', '上海', 'enabled'),
('南京南', '南京', 'enabled'),
('杭州东', '杭州', 'enabled');

INSERT INTO seat_type (name, description) VALUES
('二等座', '普通二等座'),
('一等座', '舒适一等座'),
('商务座', '商务座');

INSERT INTO train (train_no, train_type, start_station_id, end_station_id, depart_time, arrive_time, duration, status) VALUES
('G101', '高铁', 1, 2, '08:00:00', '13:28:00', '5小时28分', 'enabled'),
('D305', '动车', 3, 4, '09:30:00', '11:45:00', '2小时15分', 'enabled');

INSERT INTO train_station (train_id, station_id, sequence_no, arrive_time, depart_time, stop_minutes) VALUES
(1, 1, 1, NULL, '08:00:00', 0),
(1, 3, 2, '11:20:00', '11:26:00', 6),
(1, 2, 3, '13:28:00', NULL, 0),
(2, 3, 1, NULL, '09:30:00', 0),
(2, 4, 2, '11:45:00', NULL, 0);

INSERT INTO ticket_inventory (train_id, seat_type_id, travel_date, price, total_count, remaining_count) VALUES
(1, 1, CURDATE(), 553.00, 120, 96),
(1, 2, CURDATE(), 933.00, 60, 38),
(1, 3, CURDATE(), 1748.00, 20, 8),
(2, 1, CURDATE(), 117.00, 100, 76),
(2, 2, CURDATE(), 188.00, 50, 19);

INSERT INTO passenger (user_id, name, id_card, phone) VALUES
(2, '张三', '110101200001010011', '13900000000');
