-- =============================================================================
-- CreatorAI Studio - MySQL Database Initialization Script
-- Run this in MySQL Workbench or MySQL Command Line Client as root.
-- IMPORTANT: Replace 'CHANGE_TO_YOUR_STRONG_PASSWORD' before running!
-- =============================================================================

CREATE DATABASE IF NOT EXISTS creatorai_db
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

CREATE USER IF NOT EXISTS 'creatorai_user'@'localhost'
  IDENTIFIED BY 'CHANGE_TO_YOUR_STRONG_PASSWORD';

CREATE USER IF NOT EXISTS 'creatorai_user'@'127.0.0.1'
  IDENTIFIED BY 'CHANGE_TO_YOUR_STRONG_PASSWORD';

GRANT ALL PRIVILEGES ON creatorai_db.* TO 'creatorai_user'@'localhost';
GRANT ALL PRIVILEGES ON creatorai_db.* TO 'creatorai_user'@'127.0.0.1';

FLUSH PRIVILEGES;
