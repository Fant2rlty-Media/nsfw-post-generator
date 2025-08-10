# API Endpoints Reference

**Version:** 1.0.0  
**Last Updated:** August 10, 2025  
**Document Status:** Approved

## Overview

This document provides a comprehensive reference for all API endpoints in the NSFW Novel Generator application. Each endpoint is documented with its purpose, request/response formats, authentication requirements, and example usage.

## Base URL

All API endpoints are relative to the base URL:

- **Development**: `http://localhost:5000/api`
- **Production**: `https://api.example.com/api`

## Authentication

Most endpoints require authentication using one of the following methods:

- **API Key**: Include in the `X-API-Key` header
- **JWT Token**: Include in the `Authorization` header as `Bearer {token}`

## Content Generation Endpoints

### Generate Content

Generates new content based on a prompt.

- **URL**: `/generate`
- **Method**: `POST`
- **Authentication**: Required

#### Request Body

```json
{
  "prompt": "Write a story about...",
  "platform": "reddit",
  "max_length": 1000,
  "temperature": 0.7
}
```

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| prompt | string | Yes | The input prompt for content generation |
| platform | string | No | Target platform (reddit, twitter, blog, etc.) |
| max_length | integer | No | Maximum length of generated content (default: 1000) |
| temperature | float | No | Creativity parameter (0.0-1.0, default: 0.7) |

#### Response

```json
{
  "content_id": "123e4567-e89b-12d3-a456-426614174000",
  "text": "Generated content text...",
  "platform": "reddit",
  "created_at": "2025-08-10T12:00:00Z"
}
```

| Field | Type | Description |
|-------|------|-------------|
| content_id | string | Unique identifier for the generated content |
| text | string | The generated content |
| platform | string | The platform the content was generated for |
| created_at | string | Timestamp of content generation (ISO 8601) |

#### Error Responses

| Status Code | Description |
|-------------|-------------|
| 400 | Bad Request - Invalid parameters |
| 401 | Unauthorized - Authentication required |
| 429 | Too Many Requests - Rate limit exceeded |
| 500 | Internal Server Error |

#### Example

```bash
curl -X POST https://api.example.com/api/generate \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer {token}" \
  -d '{"prompt": "Write a story about...", "platform": "reddit", "max_length": 1000}'
```

## Affiliate Widget Endpoints

### Get Widget

Retrieves an affiliate widget for a specific content.

- **URL**: `/widget`
- **Method**: `GET`
- **Authentication**: Required

#### Query Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| content_id | string | Yes | ID of the content to get widgets for |
| platform | string | No | Platform to target (defaults to content's platform) |
| position | string | No | Widget position (after-content, within-content, sidebar) |
| max_offers | integer | No | Maximum number of offers to include (default: 3) |

#### Response

```json
{
  "widget_id": "widget-123",
  "html": "<div class=\"affiliate-widget\">...</div>",
  "offers": [
    {
      "offer_id": "offer-123",
      "title": "Product Title",
      "description": "Product description...",
      "image_url": "https://example.com/image.jpg",
      "tracking_url": "https://track.example.com/click?oid=offer-123&cid=content-123"
    }
  ],
  "tracking": {
    "impression_url": "https://track.example.com/impression?wid=widget-123&cid=content-123"
  }
}
```

#### Error Responses

| Status Code | Description |
|-------------|-------------|
| 400 | Bad Request - Invalid parameters |
| 401 | Unauthorized - Authentication required |
| 404 | Not Found - Content not found |
| 500 | Internal Server Error |

#### Example

```bash
curl -X GET "https://api.example.com/api/widget?content_id=123e4567-e89b-12d3-a456-426614174000&position=after-content" \
  -H "Authorization: Bearer {token}"
```

## Tracking Endpoints

### Track Impression

Records an impression of an affiliate offer.

- **URL**: `/track/impression`
- **Method**: `POST`
- **Authentication**: Optional

#### Request Body

```json
{
  "offer_id": "offer-123",
  "content_id": "content-123",
  "widget_id": "widget-123",
  "position": "after-content",
  "user_id": "user-123",
  "platform": "reddit"
}
```

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| offer_id | string | Yes | ID of the offer |
| content_id | string | Yes | ID of the content |
| widget_id | string | Yes | ID of the widget |
| position | string | No | Position of the widget |
| user_id | string | No | ID of the user (if authenticated) |
| platform | string | No | Platform where impression occurred |

#### Response

```json
{
  "status": "ok",
  "impression_id": "imp-123"
}
```

#### Error Responses

| Status Code | Description |
|-------------|-------------|
| 400 | Bad Request - Invalid parameters |
| 500 | Internal Server Error |

#### Example

```bash
curl -X POST https://api.example.com/api/track/impression \
  -H "Content-Type: application/json" \
  -d '{"offer_id": "offer-123", "content_id": "content-123", "widget_id": "widget-123"}'
```

### Track Click

Records a click on an affiliate offer.

- **URL**: `/track/click`
- **Method**: `POST`
- **Authentication**: Optional

#### Request Body

```json
{
  "offer_id": "offer-123",
  "content_id": "content-123",
  "impression_id": "imp-123",
  "user_id": "user-123"
}
```

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| offer_id | string | Yes | ID of the offer |
| content_id | string | Yes | ID of the content |
| impression_id | string | No | ID of the impression |
| user_id | string | No | ID of the user (if authenticated) |

#### Response

```json
{
  "status": "ok",
  "click_id": "click-123",
  "redirect_url": "https://partner.example.com/product?clickid=click-123"
}
```

#### Error Responses

| Status Code | Description |
|-------------|-------------|
| 400 | Bad Request - Invalid parameters |
| 500 | Internal Server Error |

#### Example

```bash
curl -X POST https://api.example.com/api/track/click \
  -H "Content-Type: application/json" \
  -d '{"offer_id": "offer-123", "content_id": "content-123", "impression_id": "imp-123"}'
```

### Track Conversion

Records a conversion for an affiliate offer.

- **URL**: `/track/conversion`
- **Method**: `POST`
- **Authentication**: Required (Partner API Key)

#### Request Body

```json
{
  "click_id": "click-123",
  "order_id": "order-123",
  "amount": 99.99,
  "status": "completed"
}
```

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| click_id | string | Yes | ID of the click |
| order_id | string | Yes | Partner's order ID |
| amount | number | Yes | Order amount |
| status | string | No | Order status (completed, pending, cancelled) |

#### Response

```json
{
  "status": "ok",
  "conversion_id": "conv-123"
}
```

#### Error Responses

| Status Code | Description |
|-------------|-------------|
| 400 | Bad Request - Invalid parameters |
| 401 | Unauthorized - Authentication required |
| 404 | Not Found - Click not found |
| 500 | Internal Server Error |

#### Example

```bash
curl -X POST https://api.example.com/api/track/conversion \
  -H "Content-Type: application/json" \
  -H "X-API-Key: {partner_api_key}" \
  -d '{"click_id": "click-123", "order_id": "order-123", "amount": 99.99}'
```

## Reporting Endpoints

### Get Analytics

Retrieves analytics data for a specific period.

- **URL**: `/report/analytics`
- **Method**: `GET`
- **Authentication**: Required

#### Query Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| start_date | string | Yes | Start date (YYYY-MM-DD) |
| end_date | string | Yes | End date (YYYY-MM-DD) |
| granularity | string | No | Time granularity (hourly, daily, weekly, monthly) |
| offer_id | string | No | Filter by offer ID |
| partner_id | string | No | Filter by partner ID |
| content_id | string | No | Filter by content ID |
| user_id | string | No | Filter by user ID |

#### Response

```json
{
  "period": {
    "start": "2025-08-01",
    "end": "2025-08-10",
    "granularity": "daily"
  },
  "metrics": {
    "impressions": 12500,
    "clicks": 750,
    "conversions": 25,
    "revenue": 2499.75,
    "commission": 249.98,
    "ctr": 6.0,
    "cvr": 3.33
  },
  "time_series": [
    {
      "date": "2025-08-01",
      "impressions": 1200,
      "clicks": 72,
      "conversions": 2,
      "revenue": 199.98,
      "commission": 19.99
    },
    // Additional days...
  ]
}
```

#### Error Responses

| Status Code | Description |
|-------------|-------------|
| 400 | Bad Request - Invalid parameters |
| 401 | Unauthorized - Authentication required |
| 500 | Internal Server Error |

#### Example

```bash
curl -X GET "https://api.example.com/api/report/analytics?start_date=2025-08-01&end_date=2025-08-10&granularity=daily" \
  -H "Authorization: Bearer {token}"
```

## Compliance Endpoints

### Check Compliance

Checks if content complies with affiliate disclosure requirements.

- **URL**: `/compliance/check`
- **Method**: `POST`
- **Authentication**: Required

#### Request Body

```json
{
  "content_id": "content-123",
  "platform": "reddit"
}
```

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| content_id | string | Yes | ID of the content to check |
| platform | string | Yes | Platform where content will be published |

#### Response

```json
{
  "content_id": "content-123",
  "is_compliant": true,
  "issues": [],
  "suggestions": [
    {
      "type": "disclosure",
      "text": "This post contains affiliate links. We may earn a commission for purchases made through these links."
    }
  ]
}
```

#### Error Responses

| Status Code | Description |
|-------------|-------------|
| 400 | Bad Request - Invalid parameters |
| 401 | Unauthorized - Authentication required |
| 404 | Not Found - Content not found |
| 500 | Internal Server Error |

#### Example

```bash
curl -X POST https://api.example.com/api/compliance/check \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer {token}" \
  -d '{"content_id": "content-123", "platform": "reddit"}'
```

## Related Documentation

- [API Overview](./01-api-overview.md)
- [Request/Response Examples](./03-request-response-examples.md)
- [Error Handling](./04-error-handling.md)
- [System Architecture](../02-architecture/01-system-architecture.md)