CREATE DATABASE matruheal;

USE matruheal;

CREATE TABLE screenings (
  id INT AUTO_INCREMENT PRIMARY KEY,
  score INT,
  risk VARCHAR(20),
  district VARCHAR(50),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
