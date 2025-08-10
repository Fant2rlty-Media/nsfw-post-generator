# A/B Testing Framework

**Version:** 1.0.0  
**Last Updated:** August 10, 2025  
**Document Status:** Approved

## Overview

The A/B Testing Framework enables systematic testing of different affiliate marketing strategies to optimize conversion rates. This document describes the framework's architecture, components, and implementation details.

## Framework Architecture

The A/B testing framework consists of several interconnected components:

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│ Test Definition │────▶│ Variant Assignment │────▶│ Performance Tracking │
└────────┬────────┘     └────────┬────────┘     └────────┬────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│ Test Management │◀────│ User Interaction│◀────│ Statistical Analysis │
└────────┬────────┘     └─────────────────┘     └─────────────────┘
         │
         ▼
┌─────────────────┐
│ Results Reporting│
└─────────────────┘
```

## Key Components

### 1. Test Management System

The test management system handles the creation and management of A/B tests:

```python
class TestManagementSystem:
    def __init__(self, db_client):
        self.db_client = db_client
        self.tests = {}
        self.load_tests()
    
    def load_tests(self):
        """Load test definitions from the database"""
        tests = self.db_client.query(
            "SELECT id, name, description, status, start_date, end_date, "
            "traffic_percentage, variants, success_metrics, targeting_rules, "
            "created_at, updated_at FROM ab_tests",
            []
        )
        
        for test in tests:
            self.tests[test['id']] = {
                'id': test['id'],
                'name': test['name'],
                'description': test['description'],
                'status': test['status'],
                'start_date': test['start_date'],
                'end_date': test['end_date'],
                'traffic_percentage': test['traffic_percentage'],
                'variants': json.loads(test['variants']),
                'success_metrics': json.loads(test['success_metrics']),
                'targeting_rules': json.loads(test['targeting_rules']),
                'created_at': test['created_at'],
                'updated_at': test['updated_at']
            }
    
    def create_test(self, name, description, variants, success_metrics, 
                   targeting_rules=None, traffic_percentage=100, 
                   start_date=None, end_date=None, status='draft'):
        """Create a new A/B test"""
        test_id = str(uuid.uuid4())
        
        # Set default start date if not provided
        if start_date is None:
            start_date = datetime.now()
        
        test = {
            'id': test_id,
            'name': name,
            'description': description,
            'status': status,
            'start_date': start_date,
            'end_date': end_date,
            'traffic_percentage': traffic_percentage,
            'variants': variants,
            'success_metrics': success_metrics,
            'targeting_rules': targeting_rules or {},
            'created_at': datetime.now(),
            'updated_at': datetime.now()
        }
        
        # Store in database
        self.db_client.execute(
            "INSERT INTO ab_tests "
            "(id, name, description, status, start_date, end_date, "
            "traffic_percentage, variants, success_metrics, targeting_rules, "
            "created_at, updated_at) "
            "VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12)",
            [
                test_id,
                name,
                description,
                status,
                start_date,
                end_date,
                traffic_percentage,
                json.dumps(variants),
                json.dumps(success_metrics),
                json.dumps(targeting_rules or {}),
                test['created_at'],
                test['updated_at']
            ]
        )
        
        # Add to in-memory cache
        self.tests[test_id] = test
        
        return test
    
    def start_test(self, test_id):
        """Start an A/B test"""
        if test_id not in self.tests:
            raise ValueError(f"Test not found: {test_id}")
        
        test = self.tests[test_id]
        
        # Check if test can be started
        if test['status'] != 'draft':
            raise ValueError(f"Test cannot be started: {test['status']}")
        
        # Update test status
        test['status'] = 'active'
        test['start_date'] = datetime.now()
        test['updated_at'] = datetime.now()
        
        # Update in database
        self.db_client.execute(
            "UPDATE ab_tests SET status = $1, start_date = $2, updated_at = $3 WHERE id = $4",
            [test['status'], test['start_date'], test['updated_at'], test_id]
        )
        
        return test
    
    def stop_test(self, test_id, reason=None):
        """Stop an A/B test"""
        if test_id not in self.tests:
            raise ValueError(f"Test not found: {test_id}")
        
        test = self.tests[test_id]
        
        # Check if test can be stopped
        if test['status'] != 'active':
            raise ValueError(f"Test cannot be stopped: {test['status']}")
        
        # Update test status
        test['status'] = 'stopped'
        test['end_date'] = datetime.now()
        test['updated_at'] = datetime.now()
        
        if reason:
            test['stop_reason'] = reason
        
        # Update in database
        self.db_client.execute(
            "UPDATE ab_tests SET status = $1, end_date = $2, updated_at = $3, "
            "stop_reason = $4 WHERE id = $5",
            [test['status'], test['end_date'], test['updated_at'], 
             reason, test_id]
        )
        
        return test
    
    def complete_test(self, test_id, winning_variant=None):
        """Complete an A/B test with a winning variant"""
        if test_id not in self.tests:
            raise ValueError(f"Test not found: {test_id}")
        
        test = self.tests[test_id]
        
        # Check if test can be completed
        if test['status'] != 'active' and test['status'] != 'stopped':
            raise ValueError(f"Test cannot be completed: {test['status']}")
        
        # Update test status
        test['status'] = 'completed'
        test['end_date'] = datetime.now()
        test['updated_at'] = datetime.now()
        
        if winning_variant:
            test['winning_variant'] = winning_variant
        
        # Update in database
        self.db_client.execute(
            "UPDATE ab_tests SET status = $1, end_date = $2, updated_at = $3, "
            "winning_variant = $4 WHERE id = $5",
            [test['status'], test['end_date'], test['updated_at'], 
             winning_variant, test_id]
        )
        
        return test
    
    def get_active_tests(self):
        """Get all active A/B tests"""
        active_tests = {}
        
        for test_id, test in self.tests.items():
            if test['status'] == 'active':
                active_tests[test_id] = test
        
        return active_tests
```

### 2. Variant Assignment System

The variant assignment system assigns users to test variants:

```python
class VariantAssignmentSystem:
    def __init__(self, db_client, test_management_system):
        self.db_client = db_client
        self.test_management_system = test_management_system
        self.assignment_cache = {}
    
    def get_variant_assignment(self, user_id, test_id):
        """Get the variant assignment for a user in a test"""
        # Check cache first
        cache_key = f"{user_id}:{test_id}"
        if cache_key in self.assignment_cache:
            return self.assignment_cache[cache_key]
        
        # Check database for existing assignment
        assignment = self.db_client.query_one(
            "SELECT variant_id FROM test_assignments "
            "WHERE user_id = $1 AND test_id = $2",
            [user_id, test_id]
        )
        
        if assignment:
            variant_id = assignment['variant_id']
            self.assignment_cache[cache_key] = variant_id
            return variant_id
        
        # No existing assignment, create a new one
        variant_id = self.create_assignment(user_id, test_id)
        self.assignment_cache[cache_key] = variant_id
        
        return variant_id
    
    def create_assignment(self, user_id, test_id):
        """Create a new variant assignment for a user"""
        # Get test details
        test = self.test_management_system.get_test_by_id(test_id)
        if not test:
            raise ValueError(f"Test not found: {test_id}")
        
        # Check if test is active
        if test['status'] != 'active':
            raise ValueError(f"Test is not active: {test['status']}")
        
        # Get variants with weights
        variants = test['variants']
        
        # Assign variant based on weights
        variant_id = self.weighted_random_selection(variants)
        
        # Store assignment in database
        self.db_client.execute(
            "INSERT INTO test_assignments "
            "(user_id, test_id, variant_id, assigned_at) "
            "VALUES ($1, $2, $3, $4)",
            [user_id, test_id, variant_id, datetime.now()]
        )
        
        return variant_id
    
    def weighted_random_selection(self, variants):
        """Select a variant based on weights"""
        # Extract variant IDs and weights
        variant_ids = []
        weights = []
        
        for variant in variants:
            variant_ids.append(variant['id'])
            weights.append(variant.get('weight', 1))
        
        # Normalize weights
        total_weight = sum(weights)
        normalized_weights = [w / total_weight for w in weights]
        
        # Random selection
        return random.choices(variant_ids, weights=normalized_weights, k=1)[0]
```

### 3. Test Tracking System

The test tracking system tracks user interactions with test variants:

```python
class TestTrackingSystem:
    def __init__(self, db_client, variant_assignment_system):
        self.db_client = db_client
        self.variant_assignment_system = variant_assignment_system
    
    def track_impression(self, user_id, test_id, content_id=None, metadata=None):
        """Track an impression for a test variant"""
        # Get variant assignment
        variant_id = self.variant_assignment_system.get_variant_assignment(user_id, test_id)
        
        # Record impression
        self.db_client.execute(
            "INSERT INTO test_impressions "
            "(user_id, test_id, variant_id, content_id, metadata, timestamp) "
            "VALUES ($1, $2, $3, $4, $5, $6)",
            [
                user_id,
                test_id,
                variant_id,
                content_id,
                json.dumps(metadata or {}),
                datetime.now()
            ]
        )
    
    def track_click(self, user_id, test_id, content_id=None, metadata=None):
        """Track a click for a test variant"""
        # Get variant assignment
        variant_id = self.variant_assignment_system.get_variant_assignment(user_id, test_id)
        
        # Record click
        self.db_client.execute(
            "INSERT INTO test_clicks "
            "(user_id, test_id, variant_id, content_id, metadata, timestamp) "
            "VALUES ($1, $2, $3, $4, $5, $6)",
            [
                user_id,
                test_id,
                variant_id,
                content_id,
                json.dumps(metadata or {}),
                datetime.now()
            ]
        )
    
    def track_conversion(self, user_id, test_id, content_id=None, value=None, metadata=None):
        """Track a conversion for a test variant"""
        # Get variant assignment
        variant_id = self.variant_assignment_system.get_variant_assignment(user_id, test_id)
        
        # Record conversion
        self.db_client.execute(
            "INSERT INTO test_conversions "
            "(user_id, test_id, variant_id, content_id, value, metadata, timestamp) "
            "VALUES ($1, $2, $3, $4, $5, $6, $7)",
            [
                user_id,
                test_id,
                variant_id,
                content_id,
                value,
                json.dumps(metadata or {}),
                datetime.now()
            ]
        )
```

### 4. Test Analysis System

The test analysis system analyzes test results and determines winners:

```python
class TestAnalysisSystem:
    def __init__(self, db_client, test_management_system):
        self.db_client = db_client
        self.test_management_system = test_management_system
    
    def analyze_test(self, test_id):
        """Analyze test results"""
        # Get test details
        test = self.test_management_system.get_test_by_id(test_id)
        if not test:
            raise ValueError(f"Test not found: {test_id}")
        
        # Get test metrics
        metrics = test['success_metrics']
        
        # Analyze each metric
        results = {}
        
        for metric in metrics:
            metric_type = metric['type']
            
            if metric_type == 'click_rate':
                results[metric_type] = self.analyze_click_rate(test_id)
            elif metric_type == 'conversion_rate':
                results[metric_type] = self.analyze_conversion_rate(test_id)
            elif metric_type == 'revenue_per_user':
                results[metric_type] = self.analyze_revenue_per_user(test_id)
            elif metric_type == 'custom':
                results[metric_type] = self.analyze_custom_metric(test_id, metric)
        
        # Determine overall winner
        winner = self.determine_winner(results, metrics)
        
        # Store analysis results
        self.store_analysis_results(test_id, results, winner)
        
        return {
            'test_id': test_id,
            'results': results,
            'winner': winner
        }
    
    def analyze_click_rate(self, test_id):
        """Analyze click rate for each variant"""
        # Get impression counts
        impressions = self.db_client.query(
            "SELECT variant_id, COUNT(*) as count "
            "FROM test_impressions "
            "WHERE test_id = $1 "
            "GROUP BY variant_id",
            [test_id]
        )
        
        # Get click counts
        clicks = self.db_client.query(
            "SELECT variant_id, COUNT(*) as count "
            "FROM test_clicks "
            "WHERE test_id = $1 "
            "GROUP BY variant_id",
            [test_id]
        )
        
        # Calculate click rates
        impression_dict = {i['variant_id']: i['count'] for i in impressions}
        click_dict = {c['variant_id']: c['count'] for c in clicks}
        
        results = {}
        
        for variant_id, impression_count in impression_dict.items():
            click_count = click_dict.get(variant_id, 0)
            click_rate = (click_count / impression_count) * 100 if impression_count > 0 else 0
            
            results[variant_id] = {
                'impressions': impression_count,
                'clicks': click_count,
                'click_rate': click_rate
            }
        
        # Calculate statistical significance
        if len(results) >= 2:
            self.calculate_significance(results, 'click_rate')
        
        return results
    
    def calculate_significance(self, results, metric_key):
        """Calculate statistical significance between variants"""
        from scipy import stats
        
        # Get variant IDs and metric values
        variant_ids = list(results.keys())
        
        # Choose a control variant (first one)
        control_id = variant_ids[0]
        control = results[control_id]
        
        # Compare each variant to control
        for variant_id in variant_ids[1:]:
            variant = results[variant_id]
            
            # Perform statistical test based on metric type
            if metric_key == 'click_rate':
                # Z-test for proportions
                p_value = self.z_test_proportions(
                    control['clicks'], control['impressions'],
                    variant['clicks'], variant['impressions']
                )
            elif metric_key == 'conversion_rate':
                # Z-test for proportions
                p_value = self.z_test_proportions(
                    control['conversions'], control['clicks'],
                    variant['conversions'], variant['clicks']
                )
            elif metric_key == 'revenue_per_user':
                # T-test for means
                # Note: This is simplified; in practice, you'd need the actual revenue values
                p_value = 0.05  # Placeholder
            else:
                p_value = 0.05  # Default
            
            # Store significance results
            variant['p_value'] = p_value
            variant['significant'] = p_value < 0.05
            variant['better_than_control'] = variant[metric_key] > control[metric_key]
    
    def determine_winner(self, results, metrics):
        """Determine the overall winner based on multiple metrics"""
        # Get variant IDs
        variant_ids = set()
        for metric_type, metric_results in results.items():
            variant_ids.update(metric_results.keys())
        
        variant_ids = list(variant_ids)
        
        # Calculate overall score for each variant
        scores = {variant_id: 0 for variant_id in variant_ids}
        
        for metric in metrics:
            metric_type = metric['type']
            weight = metric.get('weight', 1)
            
            if metric_type not in results:
                continue
            
            metric_results = results[metric_type]
            
            # Find best variant for this metric
            best_value = -float('inf')
            best_variant = None
            
            for variant_id, variant_results in metric_results.items():
                value = variant_results.get(metric_type.replace('_rate', '_rate'), 0)
                
                if value > best_value:
                    best_value = value
                    best_variant = variant_id
            
            # Award points to the best variant
            if best_variant:
                scores[best_variant] += weight
        
        # Find variant with highest score
        best_score = -float('inf')
        winner = None
        
        for variant_id, score in scores.items():
            if score > best_score:
                best_score = score
                winner = variant_id
        
        return winner
```

### 5. Integration with Widget System

The A/B testing framework integrates with the widget system:

```javascript
// Integration with widget system
class ABTestIntegration {
  constructor(widgetManager, testClient) {
    this.widgetManager = widgetManager;
    this.testClient = testClient;
  }
  
  async applyTestVariants(userId, contentId, platform) {
    // Get active tests for this user
    const activeTests = await this.testClient.getActiveTests(userId);
    
    if (!activeTests || activeTests.length === 0) {
      return null;
    }
    
    // Apply test variants to widget configuration
    const testConfigs = {};
    
    for (const test of activeTests) {
      // Get user's variant assignment
      const variantId = await this.testClient.getVariantAssignment(userId, test.id);
      
      // Find variant configuration
      const variant = test.variants.find(v => v.id === variantId);
      
      if (variant && variant.config) {
        // Track impression
        this.testClient.trackImpression(userId, test.id, contentId, {
          platform: platform
        });
        
        // Store test configuration
        testConfigs[test.id] = {
          testId: test.id,
          variantId: variantId,
          config: variant.config
        };
      }
    }
    
    return testConfigs;
  }
  
  applyTestConfigToWidget(widgetConfig, testConfigs) {
    if (!testConfigs || Object.keys(testConfigs).length === 0) {
      return widgetConfig;
    }
    
    // Create a copy of the widget configuration
    const newConfig = { ...widgetConfig };
    
    // Apply each test configuration
    for (const testId in testConfigs) {
      const testConfig = testConfigs[testId];
      
      // Apply position
      if (testConfig.config.position) {
        newConfig.position = testConfig.config.position;
      }
      
      // Apply template
      if (testConfig.config.template) {
        newConfig.templateId = testConfig.config.template;
      }
      
      // Apply offer count
      if (testConfig.config.offer_count) {
        newConfig.maxOffers = testConfig.config.offer_count;
      }
      
      // Apply CTA text
      if (testConfig.config.cta_text) {
        if (!newConfig.styles) newConfig.styles = {};
        newConfig.styles.ctaText = testConfig.config.cta_text;
      }
      
      // Apply disclosure type
      if (testConfig.config.disclosure_type) {
        newConfig.disclosure = testConfig.config.disclosure_type;
      }
      
      // Set test ID
      newConfig.testId = testId;
    }
    
    return newConfig;
  }
  
  trackWidgetClick(userId, testConfigs, offerId) {
    if (!testConfigs || Object.keys(testConfigs).length === 0) {
      return;
    }
    
    // Track click for each test
    for (const testId in testConfigs) {
      this.testClient.trackClick(userId, testId, null, {
        offer_id: offerId
      });
    }
  }
  
  trackWidgetConversion(userId, testConfigs, offerId, value) {
    if (!testConfigs || Object.keys(testConfigs).length === 0) {
      return;
    }
    
    // Track conversion for each test
    for (const testId in testConfigs) {
      this.testClient.trackConversion(userId, testId, null, value, {
        offer_id: offerId
      });
    }
  }
}
```

## Test Types and Examples

### Widget Placement Test

Tests different placements of affiliate widgets:

```javascript
{
  name: 'Widget Placement Test',
  description: 'Testing different placements of affiliate widgets',
  variants: [
    {
      id: 'control',
      name: 'After Content',
      description: 'Widget placed after the content',
      config: {
        position: 'after-content'
      },
      weight: 50
    },
    {
      id: 'variant_a',
      name: 'Within Content',
      description: 'Widget placed within the content',
      config: {
        position: 'within-content'
      },
      weight: 25
    },
    {
      id: 'variant_b',
      name: 'Sidebar',
      description: 'Widget placed in the sidebar',
      config: {
        position: 'sidebar'
      },
      weight: 25
    }
  ],
  success_metrics: [
    {
      type: 'click_rate',
      weight: 1
    },
    {
      type: 'conversion_rate',
      weight: 2
    }
  ]
}
```

### Widget Design Test

Tests different designs of affiliate widgets:

```javascript
{
  name: 'Widget Design Test',
  description: 'Testing different designs of affiliate widgets',
  variants: [
    {
      id: 'control',
      name: 'Standard Design',
      description: 'Standard widget design',
      config: {
        template: 'standard'
      },
      weight: 50
    },
    {
      id: 'variant_a',
      name: 'Minimalist Design',
      description: 'Minimalist widget design',
      config: {
        template: 'minimalist'
      },
      weight: 25
    },
    {
      id: 'variant_b',
      name: 'Bold Design',
      description: 'Bold widget design',
      config: {
        template: 'bold'
      },
      weight: 25
    }
  ],
  success_metrics: [
    {
      type: 'click_rate',
      weight: 1
    },
    {
      type: 'conversion_rate',
      weight: 2
    }
  ]
}
```

### Call-to-Action Test

Tests different call-to-action text:

```javascript
{
  name: 'Call-to-Action Test',
  description: 'Testing different call-to-action text',
  variants: [
    {
      id: 'control',
      name: 'Learn More',
      description: 'Standard "Learn More" CTA',
      config: {
        cta_text: 'Learn More'
      },
      weight: 33
    },
    {
      id: 'variant_a',
      name: 'Buy Now',
      description: 'Direct "Buy Now" CTA',
      config: {
        cta_text: 'Buy Now'
      },
      weight: 33
    },
    {
      id: 'variant_b',
      name: 'Get Discount',
      description: 'Value-focused "Get Discount" CTA',
      config: {
        cta_text: 'Get Discount'
      },
      weight: 34
    }
  ],
  success_metrics: [
    {
      type: 'click_rate',
      weight: 1
    },
    {
      type: 'conversion_rate',
      weight: 2
    }
  ]
}
```

## Statistical Methods

The framework uses several statistical methods to analyze test results:

### Z-Test for Proportions

Used for comparing click-through rates and conversion rates:

```python
def z_test_proportions(count1, total1, count2, total2):
    """Perform a Z-test for two proportions"""
    from scipy import stats
    
    # Calculate proportions
    p1 = count1 / total1 if total1 > 0 else 0
    p2 = count2 / total2 if total2 > 0 else 0
    
    # Calculate pooled proportion
    p_pooled = (count1 + count2) / (total1 + total2) if (total1 + total2) > 0 else 0
    
    # Calculate standard error
    se = math.sqrt(p_pooled * (1 - p_pooled) * (1/total1 + 1/total2))
    
    # Calculate Z-score
    if se == 0:
        return 1.0  # No significant difference
    
    z = (p1 - p2) / se
    
    # Calculate p-value (two-tailed)
    p_value = 2 * (1 - stats.norm.cdf(abs(z)))
    
    return p_value
```

### T-Test for Means

Used for comparing revenue per user and other continuous metrics:

```python
def t_test_means(values1, values2):
    """Perform a T-test for two means"""
    from scipy import stats
    
    # Perform t-test
    t_stat, p_value = stats.ttest_ind(values1, values2, equal_var=False)
    
    return p_value
```

## Best Practices

### Test Design

1. **Clear Hypothesis**: Define a clear hypothesis for each test
2. **Single Variable**: Test one variable at a time for clear results
3. **Sufficient Sample Size**: Ensure enough traffic for statistical significance
4. **Control Group**: Always include a control group for comparison
5. **Random Assignment**: Assign users randomly to variants

### Test Duration

1. **Minimum Duration**: Run tests for at least 1-2 weeks
2. **Full Cycle Coverage**: Include weekdays and weekends
3. **Statistical Significance**: Continue until reaching statistical significance
4. **Seasonal Factors**: Consider seasonal variations in user behavior

### Analysis and Interpretation

1. **Statistical Significance**: Use p-value < 0.05 as threshold
2. **Multiple Metrics**: Consider multiple success metrics
3. **Segment Analysis**: Analyze results across different user segments
4. **Long-term Impact**: Consider long-term effects beyond immediate metrics

## Related Documentation

- [Widget System](./04-widget-system.md)
- [Tracking System](./05-tracking-system.md)
- [Reporting System](./06-reporting-system.md)
- [User Segmentation](./07-user-segmentation.md)