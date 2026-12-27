CREATE DATABASE IF NOT EXISTS `algerian_real_estate` CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;
USE `algerian_real_estate`;

CREATE TABLE IF NOT EXISTS data_sources (
    source_code VARCHAR(40) PRIMARY KEY,
    label VARCHAR(120) NOT NULL,
    homepage VARCHAR(500) NULL
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS property_types (
    type_code VARCHAR(50) PRIMARY KEY
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS wilayas (
    wilaya_id VARCHAR(100) PRIMARY KEY,
    name_en VARCHAR(150) NOT NULL,
    name_local VARCHAR(150) NOT NULL,
    code_candidate SMALLINT UNSIGNED UNIQUE,
    latitude DECIMAL(10,7) NOT NULL,
    longitude DECIMAL(10,7) NOT NULL,
    source_code VARCHAR(40) NOT NULL,
    collection_date DATETIME NOT NULL,
    CONSTRAINT fk_wilaya_source FOREIGN KEY (source_code) REFERENCES data_sources(source_code),
    CHECK (latitude BETWEEN -90 AND 90 AND longitude BETWEEN -180 AND 180)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS communes (
    commune_id VARCHAR(180) PRIMARY KEY,
    wilaya_id VARCHAR(100) NOT NULL,
    name_en VARCHAR(150) NOT NULL,
    name_local VARCHAR(150) NOT NULL,
    daira_reference_id VARCHAR(180) NOT NULL,
    postal_code VARCHAR(20),
    latitude DECIMAL(10,7) NOT NULL,
    longitude DECIMAL(10,7) NOT NULL,
    source_code VARCHAR(40) NOT NULL,
    collection_date DATETIME NOT NULL,
    UNIQUE KEY uq_commune_wilaya (commune_id, wilaya_id),
    INDEX idx_commune_wilaya_name (wilaya_id, name_en),
    CONSTRAINT fk_commune_wilaya FOREIGN KEY (wilaya_id) REFERENCES wilayas(wilaya_id),
    CONSTRAINT fk_commune_source FOREIGN KEY (source_code) REFERENCES data_sources(source_code),
    CHECK (latitude BETWEEN -90 AND 90 AND longitude BETWEEN -180 AND 180)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS properties (
    record_id VARCHAR(255) PRIMARY KEY,
    source_code VARCHAR(40) NOT NULL,
    source_file VARCHAR(255) NOT NULL,
    source_row INT UNSIGNED NOT NULL,
    listing_id VARCHAR(100),
    source_url VARCHAR(1000),
    raw_price DECIMAL(30,6),
    raw_currency VARCHAR(25),
    raw_price_unit VARCHAR(30),
    price_text VARCHAR(255),
    price_dzd DECIMAL(30,6),
    price_basis VARCHAR(30),
    raw_area DECIMAL(24,6),
    raw_area_unit VARCHAR(20),
    surface_m2 DECIMAL(24,6),
    wilaya_code_raw SMALLINT,
    wilaya_raw VARCHAR(150),
    commune_raw VARCHAR(150),
    property_type_raw VARCHAR(80),
    type_code VARCHAR(50),
    transaction_type ENUM('sale','rental','unknown') NOT NULL,
    condition_raw VARCHAR(150),
    property_condition VARCHAR(50),
    price_type VARCHAR(30),
    proximity_to_public_facilities VARCHAR(30),
    publication_date DATETIME,
    last_updated_date DATETIME,
    collection_date DATETIME,
    rooms SMALLINT,
    bathrooms SMALLINT,
    floor SMALLINT,
    building_age_years SMALLINT,
    condition_score SMALLINT,
    location_tier SMALLINT,
    has_elevator BOOLEAN,
    has_parking BOOLEAN,
    has_garden_or_terrace BOOLEAN,
    has_legal_deed BOOLEAN,
    distance_to_center_km DECIMAL(12,6),
    price_placeholder BOOLEAN NOT NULL,
    inconsistent_land_rooms BOOLEAN,
    invalid_characteristics BOOLEAN NOT NULL,
    price_outlier BOOLEAN,
    area_outlier BOOLEAN,
    extreme_price_screen BOOLEAN NOT NULL,
    wilaya_id VARCHAR(100),
    commune_id VARCHAR(180),
    geo_match_status VARCHAR(50) NOT NULL,
    price_per_m2_dzd DECIMAL(30,6),
    monthly_rent_per_m2_dzd DECIMAL(30,6),
    cross_source_duplicate_candidate BOOLEAN NOT NULL,
    UNIQUE KEY uq_source_listing (source_code, listing_id),
    UNIQUE KEY uq_source_row (source_file, source_row),
    INDEX idx_location_type_price (wilaya_id, type_code, price_dzd),
    INDEX idx_commune_type (commune_id, type_code),
    INDEX idx_transaction_basis_price (transaction_type, price_basis, price_dzd),
    INDEX idx_type_surface (type_code, surface_m2),
    CONSTRAINT fk_property_source FOREIGN KEY (source_code) REFERENCES data_sources(source_code),
    CONSTRAINT fk_property_type FOREIGN KEY (type_code) REFERENCES property_types(type_code),
    CONSTRAINT fk_property_wilaya FOREIGN KEY (wilaya_id) REFERENCES wilayas(wilaya_id),
    CONSTRAINT fk_property_commune_wilaya FOREIGN KEY (commune_id, wilaya_id) REFERENCES communes(commune_id, wilaya_id),
    CHECK (commune_id IS NULL OR wilaya_id IS NOT NULL),
    CHECK (source_row >= 2),
    CHECK (raw_price > 0 AND raw_area > 0),
    CHECK (price_dzd IS NULL OR price_dzd > 0),
    CHECK (surface_m2 IS NULL OR surface_m2 > 0),
    CHECK (price_per_m2_dzd IS NULL OR price_per_m2_dzd > 0),
    CHECK (monthly_rent_per_m2_dzd IS NULL OR monthly_rent_per_m2_dzd > 0),
    CHECK (price_placeholder = 0 OR price_dzd IS NULL),
    CHECK (rooms >= 0 AND bathrooms >= 0 AND building_age_years >= 0 AND distance_to_center_km >= 0),
    CHECK (has_elevator IN (0,1) AND has_parking IN (0,1) AND has_garden_or_terrace IN (0,1) AND has_legal_deed IN (0,1)),
    CHECK (price_placeholder IN (0,1) AND inconsistent_land_rooms IN (0,1) AND invalid_characteristics IN (0,1) AND price_outlier IN (0,1) AND area_outlier IN (0,1) AND extreme_price_screen IN (0,1) AND cross_source_duplicate_candidate IN (0,1))
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS property_source_links (
    link_id VARCHAR(255) PRIMARY KEY,
    record_id VARCHAR(255) NOT NULL,
    source_code VARCHAR(40) NOT NULL,
    source_file VARCHAR(255) NOT NULL,
    source_row INT UNSIGNED NOT NULL,
    listing_id VARCHAR(100),
    relation VARCHAR(50) NOT NULL,
    FOREIGN KEY (record_id) REFERENCES properties(record_id),
    FOREIGN KEY (source_code) REFERENCES data_sources(source_code)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS wilaya_population (
    wilaya_id VARCHAR(100) PRIMARY KEY,
    population_2008 INT UNSIGNED NOT NULL,
    original_name VARCHAR(150) NOT NULL,
    FOREIGN KEY (wilaya_id) REFERENCES wilayas(wilaya_id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS commune_context (
    commune_id VARCHAR(180) PRIMARY KEY,
    original_name VARCHAR(150) NOT NULL,
    latitude DECIMAL(10,7),
    longitude DECIMAL(10,7),
    distance_centre_km DECIMAL(12,6),
    schools INT UNSIGNED,
    stops INT UNSIGNED,
    FOREIGN KEY (commune_id) REFERENCES communes(commune_id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS economic_indicators (
    indicator_id VARCHAR(100) PRIMARY KEY,
    indicator VARCHAR(80) NOT NULL,
    year INT UNSIGNED NOT NULL,
    value DECIMAL(18,6) NOT NULL,
    UNIQUE KEY uq_indicator_year (indicator, year)
) ENGINE=InnoDB;

CREATE OR REPLACE VIEW property_details AS
SELECT p.*, w.name_en AS wilaya_name, c.name_en AS commune_name,
       COALESCE(c.latitude, w.latitude) AS latitude,
       COALESCE(c.longitude, w.longitude) AS longitude,
       CASE WHEN c.commune_id IS NOT NULL THEN 'commune' WHEN w.wilaya_id IS NOT NULL THEN 'wilaya' END AS coordinate_level,
       pop.population_2008, cc.distance_centre_km AS commune_distance_km, cc.schools, cc.stops
FROM properties p
LEFT JOIN wilayas w ON p.wilaya_id = w.wilaya_id
LEFT JOIN communes c ON p.commune_id = c.commune_id
LEFT JOIN wilaya_population pop ON p.wilaya_id=pop.wilaya_id
LEFT JOIN commune_context cc ON p.commune_id=cc.commune_id;
