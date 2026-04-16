-- Smart IoT Sensor Dashboard - MySQL Schema
-- Create and select the database
CREATE DATABASE IF NOT EXISTS iot_dashboard CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE iot_dashboard;

-- Devices table (supports multiple Arduino sensors)
CREATE TABLE IF NOT EXISTS devices (
    id         INT AUTO_INCREMENT PRIMARY KEY,
    name       VARCHAR(100) NOT NULL,
    port       VARCHAR(50),
    location   VARCHAR(150),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Sensor readings table
CREATE TABLE IF NOT EXISTS sensor_readings (
    id          BIGINT AUTO_INCREMENT PRIMARY KEY,
    device_id   INT NOT NULL,
    temperature DECIMAL(5,2),
    humidity    DECIMAL(5,2),
    light       INT,
    recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (device_id) REFERENCES devices(id) ON DELETE CASCADE,
    INDEX idx_device_time (device_id, recorded_at)
);

-- Seed a default device
INSERT INTO devices (name, port, location)
VALUES ('Arduino Uno - Lab Bench', 'COM3', 'Lab Room 101');

-- Example data (optional seed for UI testing)
INSERT INTO sensor_readings (device_id, temperature, humidity, light) VALUES
(1, 24.5, 58.3, 420),
(1, 25.0, 59.1, 435),
(1, 25.3, 60.0, 450),
(1, 25.7, 61.2, 470),
(1, 26.1, 62.0, 480);
