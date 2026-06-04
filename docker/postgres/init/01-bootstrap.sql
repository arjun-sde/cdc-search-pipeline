CREATE TABLE IF NOT EXISTS public.products (
    id BIGSERIAL PRIMARY KEY,
    sku TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    description TEXT,
    price NUMERIC(10, 2) NOT NULL,
    inventory_count INTEGER NOT NULL DEFAULT 0,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

INSERT INTO public.products (sku, name, description, price, inventory_count)
VALUES
    ('SKU-1001', 'Mechanical Keyboard', 'Hot-swappable keyboard', 129.99, 15),
    ('SKU-1002', 'Gaming Mouse', 'Wireless low-latency mouse', 79.99, 22),
    ('SKU-1003', '4K Monitor', '27 inch IPS display', 349.00, 8)
ON CONFLICT (sku) DO NOTHING;

DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'debezium') THEN
        CREATE ROLE debezium WITH LOGIN PASSWORD 'dbz' REPLICATION;
    END IF;
END
$$;

GRANT CONNECT ON DATABASE ecommerce TO debezium;
GRANT USAGE ON SCHEMA public TO debezium;
GRANT SELECT ON public.products TO debezium;

DROP PUBLICATION IF EXISTS ecommerce_pub;
CREATE PUBLICATION ecommerce_pub FOR TABLE public.products;
