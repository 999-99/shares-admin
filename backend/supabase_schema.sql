-- shares-admin: app tables in schema public.
-- Regenerate: cd backend && py -3 scripts/dump_schema_sql.py
-- Data: set DATABASE_URL to Supabase (direct network, proxy bypass for *.supabase.co), then:
--   py -3 -m app.seed

DROP TABLE IF EXISTS "users" CASCADE;
DROP TABLE IF EXISTS "nav_history" CASCADE;
DROP TABLE IF EXISTS "holdings" CASCADE;
DROP TABLE IF EXISTS "follow_ups" CASCADE;
DROP TABLE IF EXISTS "roles" CASCADE;
DROP TABLE IF EXISTS "products" CASCADE;
DROP TABLE IF EXISTS "customers" CASCADE;


CREATE TABLE customers (
	id VARCHAR(36) NOT NULL, 
	name VARCHAR(100) NOT NULL, 
	phone VARCHAR(20), 
	email VARCHAR(100), 
	company VARCHAR(200), 
	title VARCHAR(100), 
	risk_preference VARCHAR(20), 
	total_assets NUMERIC(15, 2) NOT NULL, 
	channel VARCHAR(100), 
	sales_person VARCHAR(100), 
	tags VARCHAR[], 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	updated_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	PRIMARY KEY (id)
)

;


CREATE TABLE products (
	id VARCHAR(36) NOT NULL, 
	name VARCHAR(200) NOT NULL, 
	code VARCHAR(20) NOT NULL, 
	type VARCHAR(20) NOT NULL, 
	status VARCHAR(20) NOT NULL, 
	nav NUMERIC(10, 4) NOT NULL, 
	nav_date DATE, 
	inception_date DATE, 
	inception_size NUMERIC(15, 2), 
	current_size NUMERIC(15, 2), 
	fund_manager VARCHAR(100), 
	risk_level VARCHAR(5), 
	management_fee NUMERIC(5, 4), 
	description TEXT, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	updated_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (code)
)

;


CREATE TABLE roles (
	id VARCHAR(36) NOT NULL, 
	name VARCHAR(50) NOT NULL, 
	description VARCHAR(200), 
	permissions JSON NOT NULL, 
	menu_keys JSON NOT NULL, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (name)
)

;


CREATE TABLE follow_ups (
	id VARCHAR(36) NOT NULL, 
	customer_id VARCHAR(36) NOT NULL, 
	product_id VARCHAR(36), 
	contact_type VARCHAR(20) NOT NULL, 
	content TEXT NOT NULL, 
	follow_up_date DATE NOT NULL, 
	next_action TEXT, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(customer_id) REFERENCES customers (id) ON DELETE CASCADE, 
	FOREIGN KEY(product_id) REFERENCES products (id)
)

;


CREATE TABLE holdings (
	id VARCHAR(36) NOT NULL, 
	customer_id VARCHAR(36) NOT NULL, 
	product_id VARCHAR(36) NOT NULL, 
	shares NUMERIC(15, 4), 
	amount NUMERIC(15, 2), 
	purchase_date DATE, 
	status VARCHAR(20) NOT NULL, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	updated_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	CONSTRAINT uq_customer_product UNIQUE (customer_id, product_id), 
	FOREIGN KEY(customer_id) REFERENCES customers (id) ON DELETE CASCADE, 
	FOREIGN KEY(product_id) REFERENCES products (id) ON DELETE CASCADE
)

;


CREATE TABLE nav_history (
	id VARCHAR(36) NOT NULL, 
	product_id VARCHAR(36) NOT NULL, 
	nav_date DATE NOT NULL, 
	nav NUMERIC(10, 4) NOT NULL, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(product_id) REFERENCES products (id) ON DELETE CASCADE
)

;


CREATE TABLE users (
	id VARCHAR(36) NOT NULL, 
	username VARCHAR(50) NOT NULL, 
	password_hash VARCHAR(200) NOT NULL, 
	display_name VARCHAR(100) NOT NULL, 
	email VARCHAR(100), 
	role_id VARCHAR(36) NOT NULL, 
	is_active BOOLEAN NOT NULL, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	updated_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (username), 
	FOREIGN KEY(role_id) REFERENCES roles (id)
)

;
