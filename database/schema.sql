CREATE DATABASE IF NOT EXISTS aushadhi
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;
USE aushadhi;

CREATE TABLE IF NOT EXISTS users (
  user_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  name VARCHAR(100) NOT NULL,
  email VARCHAR(254) NOT NULL,
  password_hash VARCHAR(255) NOT NULL,
  role ENUM('user', 'admin') NOT NULL DEFAULT 'user',
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (user_id),
  UNIQUE KEY uq_users_email (email),
  KEY idx_users_role (role)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS medicines (
  medicine_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  brand_name VARCHAR(255) NOT NULL,
  generic_name VARCHAR(255) NULL,
  composition TEXT NULL,
  strength VARCHAR(100) NULL,
  dosage_form VARCHAR(100) NULL,
  manufacturer VARCHAR(255) NULL,
  price DECIMAL(10,2) NULL,
  uses TEXT NULL,
  warnings TEXT NULL,
  precautions TEXT NULL,
  source_reference VARCHAR(1000) NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (medicine_id),
  KEY idx_medicines_brand (brand_name),
  KEY idx_medicines_generic (generic_name),
  KEY idx_medicines_strength (strength)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS search_history (
  search_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  user_id BIGINT UNSIGNED NOT NULL,
  medicine_id BIGINT UNSIGNED NULL,
  extracted_text TEXT NOT NULL,
  searched_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (search_id),
  KEY idx_search_user_date (user_id, searched_at),
  KEY idx_search_medicine (medicine_id),
  CONSTRAINT fk_search_user FOREIGN KEY (user_id)
    REFERENCES users (user_id) ON DELETE CASCADE,
  CONSTRAINT fk_search_medicine FOREIGN KEY (medicine_id)
    REFERENCES medicines (medicine_id) ON DELETE SET NULL
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS chat_history (
  chat_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  user_id BIGINT UNSIGNED NOT NULL,
  medicine_id BIGINT UNSIGNED NULL,
  user_message VARCHAR(1000) NOT NULL,
  bot_response TEXT NOT NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (chat_id),
  KEY idx_chat_user_date (user_id, created_at),
  KEY idx_chat_medicine (medicine_id),
  CONSTRAINT fk_chat_user FOREIGN KEY (user_id)
    REFERENCES users (user_id) ON DELETE CASCADE,
  CONSTRAINT fk_chat_medicine FOREIGN KEY (medicine_id)
    REFERENCES medicines (medicine_id) ON DELETE SET NULL
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS feedback (
  feedback_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  user_id BIGINT UNSIGNED NOT NULL,
  message VARCHAR(2000) NOT NULL,
  rating TINYINT UNSIGNED NOT NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (feedback_id),
  KEY idx_feedback_date (created_at),
  CONSTRAINT chk_feedback_rating CHECK (rating BETWEEN 1 AND 5),
  CONSTRAINT fk_feedback_user FOREIGN KEY (user_id)
    REFERENCES users (user_id) ON DELETE CASCADE
) ENGINE=InnoDB;
