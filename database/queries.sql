-- name: total_properties
SELECT COUNT(*) AS total FROM properties;

-- name: price_summary
WITH ranked AS (
    SELECT transaction_type, price_basis, price_dzd,
           ROW_NUMBER() OVER (PARTITION BY transaction_type, price_basis ORDER BY price_dzd) AS rn,
           COUNT(*) OVER (PARTITION BY transaction_type, price_basis) AS n
    FROM properties
    WHERE price_dzd IS NOT NULL AND price_basis IS NOT NULL AND transaction_type IN ('sale', 'rental')
)
SELECT transaction_type, price_basis, COUNT(*) AS observations,
       AVG(price_dzd) AS average_dzd,
       AVG(CASE WHEN rn IN (FLOOR((n + 1) / 2), FLOOR((n + 2) / 2)) THEN price_dzd END) AS median_dzd
FROM ranked GROUP BY transaction_type, price_basis ORDER BY transaction_type, price_basis;

-- name: price_per_m2_summary
WITH rates AS (
    SELECT 'sale_DZD_per_m2' AS basis, price_per_m2_dzd AS amount FROM properties WHERE price_per_m2_dzd IS NOT NULL
    UNION ALL
    SELECT 'rent_DZD_per_m2_month', monthly_rent_per_m2_dzd FROM properties WHERE monthly_rent_per_m2_dzd IS NOT NULL
), ranked AS (
    SELECT basis, amount, ROW_NUMBER() OVER (PARTITION BY basis ORDER BY amount) AS rn,
           COUNT(*) OVER (PARTITION BY basis) AS n FROM rates
)
SELECT basis, COUNT(*) AS observations, AVG(amount) AS average_dzd,
       AVG(CASE WHEN rn IN (FLOOR((n + 1) / 2), FLOOR((n + 2) / 2)) THEN amount END) AS median_dzd
FROM ranked GROUP BY basis ORDER BY basis;

-- name: by_wilaya
SELECT p.wilaya_id, w.name_en, p.geo_match_status, COUNT(*) AS observations
FROM properties p LEFT JOIN wilayas w ON p.wilaya_id = w.wilaya_id
GROUP BY p.wilaya_id, w.name_en, p.geo_match_status ORDER BY observations DESC, p.wilaya_id;

-- name: by_commune
SELECT p.commune_id, c.name_en, p.geo_match_status, COUNT(*) AS observations
FROM properties p LEFT JOIN communes c ON p.commune_id = c.commune_id
GROUP BY p.commune_id, c.name_en, p.geo_match_status ORDER BY observations DESC, p.commune_id;

-- name: by_type
SELECT type_code, COUNT(*) AS observations FROM properties
GROUP BY type_code ORDER BY observations DESC, type_code;

-- name: by_surface
SELECT transaction_type, price_basis,
       CASE WHEN surface_m2 < 80 THEN 'under 80'
            WHEN surface_m2 < 150 THEN '80 to under 150'
            WHEN surface_m2 < 300 THEN '150 to under 300'
            ELSE '300 and above' END AS surface_band_m2,
       COUNT(*) AS observations, AVG(price_dzd) AS average_dzd
FROM properties WHERE surface_m2 IS NOT NULL AND price_dzd IS NOT NULL
  AND price_basis IS NOT NULL AND transaction_type IN ('sale', 'rental')
GROUP BY transaction_type, price_basis, surface_band_m2 ORDER BY transaction_type, price_basis, surface_band_m2;

-- name: by_characteristics
SELECT transaction_type, price_basis, type_code, rooms, property_condition,
       COUNT(*) AS observations, AVG(price_dzd) AS average_dzd
FROM properties WHERE price_dzd IS NOT NULL AND price_basis IS NOT NULL AND transaction_type IN ('sale', 'rental')
GROUP BY transaction_type, price_basis, type_code, rooms, property_condition
ORDER BY transaction_type, price_basis, type_code, rooms, property_condition;

-- name: filter_properties
SELECT record_id, wilaya_id, commune_id, type_code, price_dzd, surface_m2, transaction_type, price_basis
FROM properties WHERE wilaya_id = %(wilaya_id)s AND type_code = %(type_code)s
  AND transaction_type = %(transaction_type)s AND price_basis = %(price_basis)s
  AND price_dzd BETWEEN %(min_price)s AND %(max_price)s
ORDER BY price_dzd, record_id;
