# Database Schema

**Version:** 1.0.0  
**Last Updated:** August 10, 2025  
**Document Status:** Approved

## Overview

The NSFW Novel Generator uses Supabase (PostgreSQL) as its primary data store. This document outlines the database schema, including tables, relationships, and key constraints.

## Entity Relationship Diagram

```
┌─────────┐       ┌─────────┐       ┌─────────┐
│  users  │       │ content │       │ partners│
└────┬────┘       └────┬────┘       └────┬────┘
     │                 │                 │
     │    ┌────────────┼─────────┐      │
     │    │            │         │      │
     │    │            │         │      │
┌────┼────┼────┐  ┌────┼────┐ ┌──┴──────┐
│impressions  │  │ clicks  │ │  offers │
└─────────────┘  └─────────┘ └─────────┘
     │                │          │
     │                │          │
     └────────────────┼──────────┘
                      │
               ┌──────┴──────┐
               │ conversions │
               └─────────────┘
```

## Tables

### users

Stores user account information.

```sql
CREATE TABLE users (
  id uuid PRIMARY KEY,
  email text UNIQUE NOT NULL,
  password_hash text NOT NULL,
  created_at timestamp DEFAULT now()
);
```

| Column | Type | Description |
|--------|------|-------------|
| id | uuid | Primary key |
| email | text | User's email address (unique) |
| password_hash | text | Hashed password |
| created_at | timestamp | Account creation timestamp |

### content

Stores generated content.

```sql
CREATE TABLE content (
  id uuid PRIMARY KEY,
  user_id uuid REFERENCES users(id),
  prompt text NOT NULL,
  generated_text text NOT NULL,
  platform text,
  created_at timestamp DEFAULT now()
);
```

| Column | Type | Description |
|--------|------|-------------|
| id | uuid | Primary key |
| user_id | uuid | Foreign key to users.id |
| prompt | text | User's input prompt |
| generated_text | text | AI-generated content |
| platform | text | Target platform (reddit, twitter, etc.) |
| created_at | timestamp | Content creation timestamp |

### partners

Stores affiliate partner information.

```sql
CREATE TABLE partners (
  id uuid PRIMARY KEY,
  name text NOT NULL,
  commission_rate numeric NOT NULL,
  api_key text,
  status text DEFAULT 'active',
  created_at timestamp DEFAULT now()
);
```

| Column | Type | Description |
|--------|------|-------------|
| id | uuid | Primary key |
| name | text | Partner name |
| commission_rate | numeric | Default commission rate |
| api_key | text | API key for partner integration |
| status | text | Partner status (active, inactive) |
| created_at | timestamp | Partner creation timestamp |

### offers

Stores affiliate offers.

```sql
CREATE TABLE offers (
  id uuid PRIMARY KEY,
  partner_id uuid REFERENCES partners(id),
  title text NOT NULL,
  description text,
  url text NOT NULL,
  image_url text,
  category text,
  keywords text[],
  commission_type text DEFAULT 'percentage',
  commission_value numeric NOT NULL,
  status text DEFAULT 'active',
  created_at timestamp DEFAULT now()
);
```

| Column | Type | Description |
|--------|------|-------------|
| id | uuid | Primary key |
| partner_id | uuid | Foreign key to partners.id |
| title | text | Offer title |
| description | text | Offer description |
| url | text | Destination URL |
| image_url | text | Image URL for the offer |
| category | text | Offer category |
| keywords | text[] | Keywords for matching |
| commission_type | text | 'percentage' or 'fixed' |
| commission_value | numeric | Commission amount |
| status | text | Offer status (active, inactive) |
| created_at | timestamp | Offer creation timestamp |

### impressions

Tracks affiliate widget impressions.

```sql
CREATE TABLE impressions (
  id uuid PRIMARY KEY,
  offer_id uuid REFERENCES offers(id),
  content_id uuid REFERENCES content(id),
  user_id uuid REFERENCES users(id),
  widget_id text,
  position text,
  platform text,
  ip_address text,
  user_agent text,
  timestamp timestamp DEFAULT now()
);
```

| Column | Type | Description |
|--------|------|-------------|
| id | uuid | Primary key |
| offer_id | uuid | Foreign key to offers.id |
| content_id | uuid | Foreign key to content.id |
| user_id | uuid | Foreign key to users.id |
| widget_id | text | Widget identifier |
| position | text | Widget position |
| platform | text | Platform (reddit, twitter, etc.) |
| ip_address | text | User's IP address |
| user_agent | text | User's browser agent |
| timestamp | timestamp | Impression timestamp |

### clicks

Tracks affiliate link clicks.

```sql
CREATE TABLE clicks (
  id uuid PRIMARY KEY,
  offer_id uuid REFERENCES offers(id),
  content_id uuid REFERENCES content(id),
  user_id uuid REFERENCES users(id),
  impression_id uuid REFERENCES impressions(id),
  ip_address text,
  user_agent text,
  timestamp timestamp DEFAULT now()
);
```

| Column | Type | Description |
|--------|------|-------------|
| id | uuid | Primary key |
| offer_id | uuid | Foreign key to offers.id |
| content_id | uuid | Foreign key to content.id |
| user_id | uuid | Foreign key to users.id |
| impression_id | uuid | Foreign key to impressions.id |
| ip_address | text | User's IP address |
| user_agent | text | User's browser agent |
| timestamp | timestamp | Click timestamp |

### conversions

Tracks affiliate conversions.

```sql
CREATE TABLE conversions (
  id uuid PRIMARY KEY,
  offer_id uuid REFERENCES offers(id),
  content_id uuid REFERENCES content(id),
  user_id uuid REFERENCES users(id),
  click_id uuid REFERENCES clicks(id),
  order_id text,
  amount numeric,
  commission numeric,
  status text DEFAULT 'pending',
  timestamp timestamp DEFAULT now()
);
```

| Column | Type | Description |
|--------|------|-------------|
| id | uuid | Primary key |
| offer_id | uuid | Foreign key to offers.id |
| content_id | uuid | Foreign key to content.id |
| user_id | uuid | Foreign key to users.id |
| click_id | uuid | Foreign key to clicks.id |
| order_id | text | External order identifier |
| amount | numeric | Order amount |
| commission | numeric | Commission amount |
| status | text | Conversion status (pending, approved, rejected) |
| timestamp | timestamp | Conversion timestamp |

### analytics

Stores aggregated analytics data.

```sql
CREATE TABLE analytics (
  id uuid PRIMARY KEY,
  period_start timestamp,
  period_end timestamp,
  granularity text,
  offer_id uuid REFERENCES offers(id),
  partner_id uuid REFERENCES partners(id),
  impressions int,
  clicks int,
  conversions int,
  revenue numeric,
  commission numeric,
  created_at timestamp DEFAULT now()
);
```

| Column | Type | Description |
|--------|------|-------------|
| id | uuid | Primary key |
| period_start | timestamp | Start of the period |
| period_end | timestamp | End of the period |
| granularity | text | Time granularity (hourly, daily, weekly, monthly) |
| offer_id | uuid | Foreign key to offers.id |
| partner_id | uuid | Foreign key to partners.id |
| impressions | int | Number of impressions |
| clicks | int | Number of clicks |
| conversions | int | Number of conversions |
| revenue | numeric | Total revenue |
| commission | numeric | Total commission |
| created_at | timestamp | Record creation timestamp |

### compliance_logs

Tracks compliance checks and issues.

```sql
CREATE TABLE compliance_logs (
  id uuid PRIMARY KEY,
  content_id uuid REFERENCES content(id),
  report jsonb,
  is_compliant boolean,
  created_at timestamp DEFAULT now()
);
```

| Column | Type | Description |
|--------|------|-------------|
| id | uuid | Primary key |
| content_id | uuid | Foreign key to content.id |
| report | jsonb | Compliance check report |
| is_compliant | boolean | Whether content is compliant |
| created_at | timestamp | Check timestamp |

## Indexes

```sql
-- Performance indexes
CREATE INDEX idx_content_user_id ON content(user_id);
CREATE INDEX idx_offers_partner_id ON offers(partner_id);
CREATE INDEX idx_impressions_offer_id ON impressions(offer_id);
CREATE INDEX idx_impressions_content_id ON impressions(content_id);
CREATE INDEX idx_clicks_offer_id ON clicks(offer_id);
CREATE INDEX idx_clicks_content_id ON clicks(content_id);
CREATE INDEX idx_clicks_impression_id ON clicks(impression_id);
CREATE INDEX idx_conversions_offer_id ON conversions(offer_id);
CREATE INDEX idx_conversions_click_id ON conversions(click_id);
CREATE INDEX idx_analytics_offer_id ON analytics(offer_id);
CREATE INDEX idx_analytics_partner_id ON analytics(partner_id);

-- Timestamp indexes for range queries
CREATE INDEX idx_content_created_at ON content(created_at);
CREATE INDEX idx_impressions_timestamp ON impressions(timestamp);
CREATE INDEX idx_clicks_timestamp ON clicks(timestamp);
CREATE INDEX idx_conversions_timestamp ON conversions(timestamp);
```

## Database Views

```sql
-- View for content performance
CREATE VIEW content_performance AS
SELECT 
  c.id AS content_id,
  c.user_id,
  c.platform,
  COUNT(DISTINCT i.id) AS impressions,
  COUNT(DISTINCT cl.id) AS clicks,
  COUNT(DISTINCT co.id) AS conversions,
  SUM(co.amount) AS revenue,
  SUM(co.commission) AS commission
FROM content c
LEFT JOIN impressions i ON c.id = i.content_id
LEFT JOIN clicks cl ON c.id = cl.content_id
LEFT JOIN conversions co ON c.id = co.content_id
GROUP BY c.id, c.user_id, c.platform;

-- View for offer performance
CREATE VIEW offer_performance AS
SELECT 
  o.id AS offer_id,
  o.partner_id,
  o.title,
  o.category,
  COUNT(DISTINCT i.id) AS impressions,
  COUNT(DISTINCT cl.id) AS clicks,
  COUNT(DISTINCT co.id) AS conversions,
  SUM(co.amount) AS revenue,
  SUM(co.commission) AS commission,
  CASE WHEN COUNT(DISTINCT i.id) > 0 THEN 
    (COUNT(DISTINCT cl.id)::float / COUNT(DISTINCT i.id)) * 100 
  ELSE 0 END AS ctr,
  CASE WHEN COUNT(DISTINCT cl.id) > 0 THEN 
    (COUNT(DISTINCT co.id)::float / COUNT(DISTINCT cl.id)) * 100 
  ELSE 0 END AS cvr
FROM offers o
LEFT JOIN impressions i ON o.id = i.offer_id
LEFT JOIN clicks cl ON o.id = cl.offer_id
LEFT JOIN conversions co ON o.id = co.offer_id
GROUP BY o.id, o.partner_id, o.title, o.category;
```

## Data Migration Strategy

For schema changes, we use a migration-based approach:
1. Create migration scripts in the `migrations` directory
2. Version migrations sequentially
3. Apply migrations using the migration tool
4. Include rollback procedures for each migration

## Related Documentation

- [Entity Relationships](./02-entity-relationships.md)
- [Migrations](./03-migrations.md)
- [Query Optimization](./04-query-optimization.md)
- [System Architecture](../02-architecture/01-system-architecture.md)