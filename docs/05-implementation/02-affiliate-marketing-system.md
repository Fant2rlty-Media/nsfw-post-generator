# Affiliate Marketing System

**Version:** 1.0.0  
**Last Updated:** August 10, 2025  
**Document Status:** Approved

## Overview

The Affiliate Marketing System is a core component of the NSFW Novel Generator that enables content monetization through targeted affiliate offers. This document describes the system's architecture, components, and implementation details.

## System Architecture

The affiliate marketing system consists of several interconnected components:

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│ Content Analysis│────▶│ Offer Matching  │────▶│ Widget Rendering│
└────────┬────────┘     └────────┬────────┘     └────────┬────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│ Tracking System │◀────│ User Interaction│◀────│ Compliance Check│
└────────┬────────┘     └─────────────────┘     └─────────────────┘
         │
         ▼
┌─────────────────┐     ┌─────────────────┐
│ Reporting System│────▶│ Partner Payout  │
└─────────────────┘     └─────────────────┘
```

## Key Components

### 1. Content Analysis

The content analysis component processes generated content to extract meaningful information for offer matching:

```python
def analyze_content(content, platform):
    """
    Analyze content to extract keywords, entities, topics, and sentiment.
    
    Args:
        content (str): The generated content text
        platform (str): The target platform (reddit, twitter, etc.)
        
    Returns:
        dict: Content profile with extracted information
    """
    # 1. Keyword Extraction
    keywords = extract_keywords(content)
    
    # 2. Entity Recognition
    entities = extract_entities(content)
    
    # 3. Topic Classification
    topics = classify_topics(content)
    
    # 4. Sentiment Analysis
    sentiment = analyze_sentiment(content)
    
    # 5. Adult Content Classification
    adult_score = classify_adult_content(content)
    
    # Create content profile
    content_profile = {
        "keywords": keywords,
        "entities": entities,
        "topics": topics,
        "sentiment": sentiment,
        "adult_score": adult_score,
        "platform": platform
    }
    
    return content_profile
```

#### Implementation Details

- **Keyword Extraction**: Uses TF-IDF and NLP techniques to identify important keywords
- **Entity Recognition**: Identifies products, brands, locations, etc.
- **Topic Classification**: Categorizes content into predefined topics
- **Sentiment Analysis**: Determines the emotional tone of the content
- **Adult Content Classification**: Scores content on adult themes for appropriate offer matching

### 2. Offer Matching

The offer matching component finds relevant affiliate offers based on the content profile:

```python
def match_offers(content_profile, available_offers, user_profile=None):
    """
    Match content with relevant affiliate offers.
    
    Args:
        content_profile (dict): Profile of the content
        available_offers (list): List of available offers
        user_profile (dict, optional): User profile for personalization
        
    Returns:
        list: Ranked list of matching offers
    """
    # 1. Initial filtering based on adult content score
    if content_profile["adult_score"] > ADULT_THRESHOLD:
        offers = filter_adult_appropriate_offers(available_offers)
    else:
        offers = available_offers
    
    # 2. Keyword matching
    candidate_offers = []
    for offer in offers:
        relevance_score = calculate_keyword_overlap(
            content_profile["keywords"], 
            offer["keywords"]
        )
        if relevance_score > RELEVANCE_THRESHOLD:
            candidate_offers.append({
                "offer": offer,
                "relevance_score": relevance_score
            })
    
    # 3. Topic-based matching
    for offer in candidate_offers:
        topic_score = calculate_topic_relevance(
            content_profile["topics"],
            offer["offer"]["categories"]
        )
        offer["topic_score"] = topic_score
        offer["combined_score"] = 0.7 * offer["relevance_score"] + 0.3 * topic_score
    
    # 4. Sort by combined score
    candidate_offers.sort(key=lambda x: x["combined_score"], reverse=True)
    
    # 5. Apply personalization if user profile available
    if user_profile:
        candidate_offers = personalize_offers(candidate_offers, user_profile)
    
    return candidate_offers[:MAX_RECOMMENDATIONS]
```

#### Implementation Details

- **Relevance Scoring**: Multi-factor scoring based on keyword match, topic relevance, and historical performance
- **Personalization**: Adjusts offer ranking based on user preferences and history
- **Filtering**: Ensures offers are appropriate for the content and platform
- **Ranking**: Sorts offers by relevance score for optimal placement

### 3. Widget System

The widget system renders affiliate offers in various formats and positions:

```javascript
class WidgetRenderer {
  constructor(tracker) {
    this.tracker = tracker;
    this.templates = widgetTemplates;
  }
  
  renderWidget(offers, config) {
    // Get the template
    const template = this.templates[config.templateId];
    if (!template) {
      console.error(`Template not found: ${config.templateId}`);
      return '';
    }
    
    // Filter offers based on config
    const filteredOffers = this.filterOffers(offers, config.filters);
    
    // Limit number of offers
    const limitedOffers = filteredOffers.slice(0, config.maxOffers);
    
    // Prepare data for rendering
    const renderData = this.prepareRenderData(limitedOffers, config);
    
    // Get styles
    const styles = { ...template.defaultStyles, ...config.styles };
    
    // Render the widget
    let html = '';
    
    // Add disclosure if needed
    if (config.disclosure && config.disclosure !== 'none') {
      html += this.renderDisclosure(config.disclosure);
    }
    
    // Render based on template type
    if (template.id === 'comparisonTable') {
      // Special handling for comparison table
      html += template.render({
        title: renderData.title,
        products: limitedOffers.map(offer => ({
          title: offer.title,
          image: offer.image,
          price: offer.price,
          features: offer.features || [],
          rating: offer.rating || 4.5,
          callToAction: offer.callToAction || 'Buy Now',
          trackingUrl: this.tracker.generateTrackingUrl(offer.id)
        }))
      }, styles);
    } else if (limitedOffers.length > 0) {
      // Standard rendering for single offer templates
      const offer = limitedOffers[0];
      html += template.render({
        title: offer.title,
        description: offer.description,
        image: offer.image,
        price: offer.price,
        originalPrice: offer.originalPrice,
        discount: offer.discount,
        callToAction: offer.callToAction,
        trackingUrl: this.tracker.generateTrackingUrl(offer.id)
      }, styles);
    }
    
    // Track impressions
    this.trackImpressions(limitedOffers, config);
    
    return html;
  }
}
```

#### Widget Templates

The system includes several widget templates:

1. **Text Link**: Simple text link with optional description
2. **Banner**: Banner advertisement with image and call to action
3. **Product Card**: Product card with image, title, price, and call to action
4. **Comparison Table**: Table comparing multiple products or offers
5. **Inline Recommendation**: Subtle inline recommendation within content

#### Widget Placement

Widgets can be placed in various positions:

1. **Before Content**: At the beginning of the content
2. **After Content**: At the end of the content
3. **Within Content**: Embedded within the content
4. **Sidebar**: In the sidebar area
5. **Modal**: In a modal dialog
6. **Floating**: Floating on the page

### 4. Tracking System

The tracking system monitors user interactions with affiliate offers:

```python
class TrackingSystem:
    def __init__(self, db_client):
        self.db_client = db_client
    
    def track_impression(self, offer_id, content_id, widget_id, user_id=None, metadata=None):
        """
        Track an impression of an affiliate offer.
        
        Args:
            offer_id (str): ID of the offer
            content_id (str): ID of the content
            widget_id (str): ID of the widget
            user_id (str, optional): ID of the user
            metadata (dict, optional): Additional metadata
            
        Returns:
            str: Impression ID
        """
        impression_id = str(uuid.uuid4())
        
        # Prepare impression data
        impression_data = {
            'id': impression_id,
            'offer_id': offer_id,
            'content_id': content_id,
            'widget_id': widget_id,
            'user_id': user_id,
            'ip_address': get_client_ip(),
            'user_agent': get_user_agent(),
            'timestamp': datetime.now(),
            'metadata': metadata or {}
        }
        
        # Store in database
        self.db_client.execute(
            "INSERT INTO impressions (id, offer_id, content_id, user_id, widget_id, "
            "ip_address, user_agent, timestamp, metadata) "
            "VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9)",
            [
                impression_data['id'],
                impression_data['offer_id'],
                impression_data['content_id'],
                impression_data['user_id'],
                impression_data['widget_id'],
                impression_data['ip_address'],
                impression_data['user_agent'],
                impression_data['timestamp'],
                json.dumps(impression_data['metadata'])
            ]
        )
        
        return impression_id
    
    def track_click(self, offer_id, content_id, impression_id=None, user_id=None, metadata=None):
        """
        Track a click on an affiliate offer.
        
        Args:
            offer_id (str): ID of the offer
            content_id (str): ID of the content
            impression_id (str, optional): ID of the impression
            user_id (str, optional): ID of the user
            metadata (dict, optional): Additional metadata
            
        Returns:
            dict: Click data including redirect URL
        """
        click_id = str(uuid.uuid4())
        
        # Prepare click data
        click_data = {
            'id': click_id,
            'offer_id': offer_id,
            'content_id': content_id,
            'impression_id': impression_id,
            'user_id': user_id,
            'ip_address': get_client_ip(),
            'user_agent': get_user_agent(),
            'timestamp': datetime.now(),
            'metadata': metadata or {}
        }
        
        # Store in database
        self.db_client.execute(
            "INSERT INTO clicks (id, offer_id, content_id, impression_id, user_id, "
            "ip_address, user_agent, timestamp, metadata) "
            "VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9)",
            [
                click_data['id'],
                click_data['offer_id'],
                click_data['content_id'],
                click_data['impression_id'],
                click_data['user_id'],
                click_data['ip_address'],
                click_data['user_agent'],
                click_data['timestamp'],
                json.dumps(click_data['metadata'])
            ]
        )
        
        # Get offer details
        offer = self.db_client.query_one(
            "SELECT url FROM offers WHERE id = $1",
            [offer_id]
        )
        
        # Generate redirect URL with tracking parameters
        redirect_url = self.generate_redirect_url(offer['url'], click_id)
        
        return {
            'click_id': click_id,
            'redirect_url': redirect_url
        }
    
    def track_conversion(self, click_id, order_id, amount, status='completed', metadata=None):
        """
        Track a conversion from an affiliate offer.
        
        Args:
            click_id (str): ID of the click
            order_id (str): Partner's order ID
            amount (float): Order amount
            status (str): Order status
            metadata (dict, optional): Additional metadata
            
        Returns:
            str: Conversion ID
        """
        conversion_id = str(uuid.uuid4())
        
        # Get click details
        click = self.db_client.query_one(
            "SELECT offer_id, content_id, user_id FROM clicks WHERE id = $1",
            [click_id]
        )
        
        if not click:
            raise ValueError(f"Click not found: {click_id}")
        
        # Get offer details
        offer = self.db_client.query_one(
            "SELECT commission_type, commission_value FROM offers WHERE id = $1",
            [click['offer_id']]
        )
        
        # Calculate commission
        commission = self.calculate_commission(
            amount, 
            offer['commission_type'], 
            offer['commission_value']
        )
        
        # Prepare conversion data
        conversion_data = {
            'id': conversion_id,
            'click_id': click_id,
            'offer_id': click['offer_id'],
            'content_id': click['content_id'],
            'user_id': click['user_id'],
            'order_id': order_id,
            'amount': amount,
            'commission': commission,
            'status': status,
            'timestamp': datetime.now(),
            'metadata': metadata or {}
        }
        
        # Store in database
        self.db_client.execute(
            "INSERT INTO conversions (id, click_id, offer_id, content_id, user_id, "
            "order_id, amount, commission, status, timestamp, metadata) "
            "VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11)",
            [
                conversion_data['id'],
                conversion_data['click_id'],
                conversion_data['offer_id'],
                conversion_data['content_id'],
                conversion_data['user_id'],
                conversion_data['order_id'],
                conversion_data['amount'],
                conversion_data['commission'],
                conversion_data['status'],
                conversion_data['timestamp'],
                json.dumps(conversion_data['metadata'])
            ]
        )
        
        return conversion_id
    
    def calculate_commission(self, amount, commission_type, commission_value):
        """
        Calculate commission based on amount and commission type.
        
        Args:
            amount (float): Order amount
            commission_type (str): Commission type (percentage or fixed)
            commission_value (float): Commission value
            
        Returns:
            float: Calculated commission
        """
        if commission_type == 'percentage':
            return amount * (commission_value / 100)
        elif commission_type == 'fixed':
            return commission_value
        else:
            return 0
```

#### Implementation Details

- **Impression Tracking**: Records when offers are displayed to users
- **Click Tracking**: Records when users click on offers
- **Conversion Tracking**: Records when users complete purchases
- **Fraud Detection**: Identifies and prevents fraudulent activities
- **Attribution**: Determines which touchpoints receive credit for conversions

### 5. Compliance System

The compliance system ensures proper disclosure of affiliate relationships:

```python
class ComplianceSystem:
    def __init__(self, db_client):
        self.db_client = db_client
        self.disclosure_templates = {
            'default': 'This content contains affiliate links. We may earn a commission when you click on these links.',
            'minimal': 'Contains affiliate links',
            'detailed': 'This content contains affiliate links. When you purchase through these links, we may earn an affiliate commission, at no additional cost to you. This helps support our content creation. Learn more about our affiliate disclosure.',
            'twitter': 'Contains affiliate links. We may earn a commission from purchases. #ad',
            'reddit': '[Affiliate links] We may earn a commission from purchases made through these links.',
            'blog': 'Disclosure: This post contains affiliate links. We may receive a commission for purchases made through these links.',
            'email': 'This email contains affiliate links. As an affiliate, we earn from qualifying purchases.'
        }
    
    def check_content_compliance(self, content, platform):
        """
        Check if content complies with disclosure requirements.
        
        Args:
            content (str): The content to check
            platform (str): The platform where content will be published
            
        Returns:
            dict: Compliance report
        """
        # Check for disclosure
        has_disclosure = self.check_for_disclosure(content, platform)
        
        # Create compliance report
        report = {
            'has_disclosure': has_disclosure,
            'is_compliant': has_disclosure,
            'platform': platform,
            'timestamp': datetime.now().isoformat()
        }
        
        # Add suggestions if not compliant
        if not has_disclosure:
            report['suggestions'] = [
                {
                    'type': 'disclosure',
                    'text': self.get_disclosure_for_platform(platform)
                }
            ]
        
        return report
    
    def check_for_disclosure(self, content, platform):
        """
        Check if content contains a disclosure.
        
        Args:
            content (str): The content to check
            platform (str): The platform where content will be published
            
        Returns:
            bool: Whether content contains a disclosure
        """
        # Get disclosure patterns for the platform
        patterns = self.get_disclosure_patterns(platform)
        
        # Check if any pattern matches
        for pattern in patterns:
            if re.search(pattern, content, re.IGNORECASE):
                return True
        
        return False
    
    def get_disclosure_patterns(self, platform):
        """
        Get regex patterns for disclosure detection.
        
        Args:
            platform (str): The platform where content will be published
            
        Returns:
            list: List of regex patterns
        """
        # Common disclosure patterns
        common_patterns = [
            r'affiliate\s+links?',
            r'affiliate\s+disclosure',
            r'we\s+may\s+earn\s+a\s+commission',
            r'compensated\s+for\s+purchases',
            r'paid\s+if\s+you\s+click',
            r'may\s+be\s+compensated',
            r'contains\s+paid\s+links'
        ]
        
        # Platform-specific patterns
        platform_patterns = {
            'twitter': [
                r'#ad',
                r'#affiliate',
                r'#sponsored'
            ],
            'reddit': [
                r'\[affiliate\s+links?\]',
                r'disclosure:.*affiliate'
            ],
            'blog': [
                r'disclosure:.*affiliate',
                r'this\s+post\s+contains\s+affiliate\s+links'
            ],
            'email': [
                r'this\s+email\s+contains\s+affiliate\s+links'
            ]
        }
        
        # Combine common patterns with platform-specific patterns
        patterns = common_patterns.copy()
        if platform in platform_patterns:
            patterns.extend(platform_patterns[platform])
        
        return patterns
    
    def get_disclosure_for_platform(self, platform):
        """
        Get appropriate disclosure text for a platform.
        
        Args:
            platform (str): The platform where content will be published
            
        Returns:
            str: Disclosure text
        """
        if platform in self.disclosure_templates:
            return self.disclosure_templates[platform]
        else:
            return self.disclosure_templates['default']
```

#### Implementation Details

- **Disclosure Templates**: Platform-specific disclosure templates
- **Compliance Checking**: Verifies content includes proper disclosures
- **Suggestions**: Provides appropriate disclosure text when missing
- **Logging**: Records compliance checks for audit purposes

## Integration Points

The affiliate marketing system integrates with several other components:

1. **Content Generation**: Receives generated content for analysis
2. **User Management**: Accesses user profiles for personalization
3. **Partner Management**: Retrieves partner and offer information
4. **Reporting System**: Provides data for analytics and reporting

## Configuration Options

The system can be configured through environment variables or configuration files:

```
# Affiliate System Configuration
AFFILIATE_MAX_OFFERS=3
AFFILIATE_DEFAULT_TEMPLATE=productCard
AFFILIATE_RELEVANCE_THRESHOLD=0.5
AFFILIATE_ADULT_THRESHOLD=0.7
AFFILIATE_ENABLE_PERSONALIZATION=true
AFFILIATE_ENABLE_COMPLIANCE_CHECK=true
```

## Performance Considerations

- **Caching**: Offer matching results are cached to reduce database load
- **Asynchronous Processing**: Tracking events are processed asynchronously
- **Batch Processing**: Analytics data is aggregated in batches
- **Database Indexes**: Optimized indexes for common queries

## Security Considerations

- **Input Validation**: All user inputs are validated
- **Rate Limiting**: API endpoints are rate-limited
- **Fraud Detection**: Click and conversion fraud is monitored
- **Data Protection**: Sensitive data is encrypted

## Related Documentation

- [Content Matching Algorithm](./03-content-matching-algorithm.md)
- [Widget System](./04-widget-system.md)
- [Tracking System](./05-tracking-system.md)
- [Reporting System](./06-reporting-system.md)
- [User Segmentation](./07-user-segmentation.md)
- [A/B Testing Framework](./08-ab-testing-framework.md)
- [Compliance System](./09-compliance-system.md)