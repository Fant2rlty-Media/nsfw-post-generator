# Compliance System

**Version:** 1.0.0  
**Last Updated:** August 10, 2025  
**Document Status:** Approved

## Overview

The Compliance System ensures that all affiliate marketing activities adhere to legal and regulatory requirements, particularly regarding proper disclosure of affiliate relationships. This document describes the system's architecture, components, and implementation details.

## System Architecture

The compliance system consists of several interconnected components:

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│ Disclosure      │────▶│ Content Analysis│────▶│ Compliance Check│
│ Templates       │     └────────┬────────┘     └────────┬────────┘
└─────────────────┘              │                       │
                                 ▼                       ▼
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│ Regulatory      │────▶│ Compliance      │◀────│ Compliance      │
│ Requirements    │     │ Monitoring      │     │ Reporting       │
└─────────────────┘     └─────────────────┘     └─────────────────┘
```

## Key Components

### 1. Compliance Requirements Database

The compliance requirements database stores legal and regulatory requirements:

```python
class ComplianceRequirementsDatabase:
    def __init__(self, db_client):
        self.db_client = db_client
        self.requirements = {}
        self.load_requirements()
    
    def load_requirements(self):
        """Load compliance requirements from the database"""
        requirements = self.db_client.query(
            "SELECT id, name, description, requirement_type, jurisdiction, "
            "platform, required_elements, created_at, updated_at "
            "FROM compliance_requirements",
            []
        )
        
        for req in requirements:
            self.requirements[req['id']] = {
                'id': req['id'],
                'name': req['name'],
                'description': req['description'],
                'requirement_type': req['requirement_type'],
                'jurisdiction': req['jurisdiction'],
                'platform': req['platform'],
                'required_elements': json.loads(req['required_elements']),
                'created_at': req['created_at'],
                'updated_at': req['updated_at']
            }
    
    def get_requirements_by_jurisdiction(self, jurisdiction):
        """Get requirements for a specific jurisdiction"""
        return {
            req_id: req for req_id, req in self.requirements.items()
            if req['jurisdiction'] == jurisdiction or req['jurisdiction'] == 'global'
        }
    
    def get_requirements_by_platform(self, platform):
        """Get requirements for a specific platform"""
        return {
            req_id: req for req_id, req in self.requirements.items()
            if req['platform'] == platform or req['platform'] == 'all'
        }
    
    def get_applicable_requirements(self, jurisdiction, platform):
        """Get all requirements applicable to a jurisdiction and platform"""
        applicable = {}
        
        # Add global requirements
        global_reqs = self.get_requirements_by_jurisdiction('global')
        applicable.update(global_reqs)
        
        # Add jurisdiction-specific requirements
        if jurisdiction != 'global':
            jurisdiction_reqs = self.get_requirements_by_jurisdiction(jurisdiction)
            applicable.update(jurisdiction_reqs)
        
        # Add platform-specific requirements
        if platform != 'all':
            platform_reqs = self.get_requirements_by_platform(platform)
            applicable.update(platform_reqs)
        
        return applicable
```

### 2. Disclosure Template System

The disclosure template system manages affiliate disclosure templates:

```python
class DisclosureTemplateSystem:
    def __init__(self, db_client, compliance_requirements_db):
        self.db_client = db_client
        self.compliance_requirements_db = compliance_requirements_db
        self.templates = {}
        self.load_templates()
    
    def load_templates(self):
        """Load disclosure templates from the database"""
        templates = self.db_client.query(
            "SELECT id, name, description, template_type, jurisdiction, "
            "platform, content, variables, created_at, updated_at "
            "FROM disclosure_templates",
            []
        )
        
        for template in templates:
            self.templates[template['id']] = {
                'id': template['id'],
                'name': template['name'],
                'description': template['description'],
                'template_type': template['template_type'],
                'jurisdiction': template['jurisdiction'],
                'platform': template['platform'],
                'content': template['content'],
                'variables': json.loads(template['variables']),
                'created_at': template['created_at'],
                'updated_at': template['updated_at']
            }
    
    def get_applicable_template(self, template_type, jurisdiction, platform):
        """Get the most applicable template for a given context"""
        # Try to find an exact match
        for template_id, template in self.templates.items():
            if (template['template_type'] == template_type and
                template['jurisdiction'] == jurisdiction and
                template['platform'] == platform):
                return template
        
        # Try to find a platform-specific match
        for template_id, template in self.templates.items():
            if (template['template_type'] == template_type and
                template['jurisdiction'] == jurisdiction and
                template['platform'] == 'all'):
                return template
        
        # Try to find a jurisdiction-specific match
        for template_id, template in self.templates.items():
            if (template['template_type'] == template_type and
                template['jurisdiction'] == 'global' and
                template['platform'] == platform):
                return template
        
        # Fall back to a global template
        for template_id, template in self.templates.items():
            if (template['template_type'] == template_type and
                template['jurisdiction'] == 'global' and
                template['platform'] == 'all'):
                return template
        
        return None
    
    def render_template(self, template_id, variables):
        """Render a template with variables"""
        template = self.get_template_by_id(template_id)
        if not template:
            raise ValueError(f"Template not found: {template_id}")
        
        content = template['content']
        
        # Replace variables
        for key, value in variables.items():
            placeholder = f"{{{{{key}}}}}"
            content = content.replace(placeholder, str(value))
        
        return content
    
    def get_compliant_disclosure(self, jurisdiction, platform, variables=None):
        """Get a compliant disclosure for a given context"""
        # Get applicable template
        template = self.get_applicable_template('disclosure', jurisdiction, platform)
        if not template:
            # Fall back to default template
            return self.get_default_disclosure(platform)
        
        # Render template with variables
        return self.render_template(template['id'], variables or {})
    
    def get_default_disclosure(self, platform):
        """Get a default disclosure for a platform"""
        default_disclosures = {
            'all': 'This content contains affiliate links. We may earn a commission when you click on these links.',
            'twitter': 'Contains affiliate links. We may earn a commission from purchases. #ad',
            'reddit': '[Affiliate links] We may earn a commission from purchases made through these links.',
            'blog': 'Disclosure: This post contains affiliate links. We may receive a commission for purchases made through these links.',
            'email': 'This email contains affiliate links. As an affiliate, we earn from qualifying purchases.'
        }
        
        return default_disclosures.get(platform, default_disclosures['all'])
```

### 3. Compliance Monitoring System

The compliance monitoring system checks content for compliance:

```python
class ComplianceMonitoringSystem:
    def __init__(self, db_client, compliance_requirements_db, disclosure_template_system):
        self.db_client = db_client
        self.compliance_requirements_db = compliance_requirements_db
        self.disclosure_template_system = disclosure_template_system
    
    def check_content_compliance(self, content, platform, jurisdiction, metadata=None):
        """Check if content complies with disclosure requirements"""
        # Get applicable requirements
        requirements = self.compliance_requirements_db.get_applicable_requirements(
            jurisdiction, platform
        )
        
        # Check for disclosure
        has_disclosure = self.check_for_disclosure(content, platform)
        
        # Check for required elements
        missing_elements = self.check_required_elements(content, requirements)
        
        # Check for prohibited elements
        prohibited_elements = self.check_prohibited_elements(content, requirements)
        
        # Determine compliance status
        is_compliant = has_disclosure and not missing_elements and not prohibited_elements
        
        # Create compliance report
        report = {
            'is_compliant': is_compliant,
            'has_disclosure': has_disclosure,
            'missing_elements': missing_elements,
            'prohibited_elements': prohibited_elements,
            'platform': platform,
            'jurisdiction': jurisdiction,
            'timestamp': datetime.now().isoformat()
        }
        
        # Log compliance check
        self.log_compliance_check(content, report, metadata)
        
        return report
    
    def check_for_disclosure(self, content, platform):
        """Check if content contains a disclosure"""
        # Get disclosure patterns for the platform
        patterns = self.get_disclosure_patterns(platform)
        
        # Check if any pattern matches
        for pattern in patterns:
            if re.search(pattern, content, re.IGNORECASE):
                return True
        
        return False
    
    def get_disclosure_patterns(self, platform):
        """Get regex patterns for disclosure detection"""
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
    
    def check_required_elements(self, content, requirements):
        """Check if content contains all required elements"""
        missing_elements = []
        
        for req_id, req in requirements.items():
            if req['requirement_type'] != 'required_element':
                continue
            
            for element in req['required_elements']:
                pattern = element.get('pattern')
                if pattern and not re.search(pattern, content, re.IGNORECASE):
                    missing_elements.append({
                        'requirement_id': req_id,
                        'element': element.get('name'),
                        'description': element.get('description')
                    })
        
        return missing_elements
    
    def check_prohibited_elements(self, content, requirements):
        """Check if content contains any prohibited elements"""
        prohibited_elements = []
        
        for req_id, req in requirements.items():
            if req['requirement_type'] != 'prohibited_element':
                continue
            
            for element in req['required_elements']:
                pattern = element.get('pattern')
                if pattern and re.search(pattern, content, re.IGNORECASE):
                    prohibited_elements.append({
                        'requirement_id': req_id,
                        'element': element.get('name'),
                        'description': element.get('description')
                    })
        
        return prohibited_elements
    
    def log_compliance_check(self, content, report, metadata=None):
        """Log a compliance check"""
        # Create a hash of the content for reference
        content_hash = hashlib.md5(content.encode()).hexdigest()
        
        # Store in database
        self.db_client.execute(
            "INSERT INTO compliance_logs "
            "(content_hash, report, metadata, created_at) "
            "VALUES ($1, $2, $3, $4)",
            [
                content_hash,
                json.dumps(report),
                json.dumps(metadata or {}),
                datetime.now()
            ]
        )
    
    def get_compliance_suggestions(self, content, platform, jurisdiction):
        """Get suggestions to make content compliant"""
        # Check compliance
        report = self.check_content_compliance(content, platform, jurisdiction)
        
        if report['is_compliant']:
            return {
                'is_compliant': True,
                'suggestions': []
            }
        
        suggestions = []
        
        # Suggest adding disclosure if missing
        if not report['has_disclosure']:
            disclosure = self.disclosure_template_system.get_compliant_disclosure(
                jurisdiction, platform
            )
            
            suggestions.append({
                'type': 'add_disclosure',
                'description': 'Add affiliate disclosure',
                'content': disclosure
            })
        
        # Suggest adding missing elements
        for element in report['missing_elements']:
            suggestions.append({
                'type': 'add_element',
                'description': f"Add required element: {element['element']}",
                'details': element['description']
            })
        
        # Suggest removing prohibited elements
        for element in report['prohibited_elements']:
            suggestions.append({
                'type': 'remove_element',
                'description': f"Remove prohibited element: {element['element']}",
                'details': element['description']
            })
        
        return {
            'is_compliant': False,
            'suggestions': suggestions
        }
```

### 4. Compliance Reporting System

The compliance reporting system generates compliance reports:

```python
class ComplianceReportingSystem:
    def __init__(self, db_client):
        self.db_client = db_client
    
    def generate_compliance_report(self, start_date, end_date, platform=None, jurisdiction=None):
        """Generate a compliance report for a date range"""
        # Build query
        query = """
            SELECT report, metadata, created_at
            FROM compliance_logs
            WHERE created_at >= $1 AND created_at < $2
        """
        
        params = [start_date, end_date]
        
        if platform:
            query += " AND report->>'platform' = $3"
            params.append(platform)
        
        if jurisdiction:
            query += f" AND report->>'jurisdiction' = ${len(params) + 1}"
            params.append(jurisdiction)
        
        # Execute query
        logs = self.db_client.query(query, params)
        
        # Parse reports
        reports = []
        for log in logs:
            report = json.loads(log['report'])
            report['created_at'] = log['created_at']
            report['metadata'] = json.loads(log['metadata'])
            reports.append(report)
        
        # Calculate statistics
        total_checks = len(reports)
        compliant_count = sum(1 for r in reports if r['is_compliant'])
        non_compliant_count = total_checks - compliant_count
        
        compliance_rate = (compliant_count / total_checks) * 100 if total_checks > 0 else 0
        
        # Count missing elements
        missing_elements = {}
        for report in reports:
            for element in report.get('missing_elements', []):
                element_name = element['element']
                if element_name not in missing_elements:
                    missing_elements[element_name] = 0
                missing_elements[element_name] += 1
        
        # Count prohibited elements
        prohibited_elements = {}
        for report in reports:
            for element in report.get('prohibited_elements', []):
                element_name = element['element']
                if element_name not in prohibited_elements:
                    prohibited_elements[element_name] = 0
                prohibited_elements[element_name] += 1
        
        # Format the report
        return {
            'start_date': start_date,
            'end_date': end_date,
            'platform': platform,
            'jurisdiction': jurisdiction,
            'total_checks': total_checks,
            'compliant_count': compliant_count,
            'non_compliant_count': non_compliant_count,
            'compliance_rate': compliance_rate,
            'missing_elements': missing_elements,
            'prohibited_elements': prohibited_elements,
            'reports': reports
        }
```

## Regulatory Requirements

The compliance system is designed to meet the requirements of various regulatory bodies:

### FTC (Federal Trade Commission)

The FTC requires clear and conspicuous disclosure of affiliate relationships:

```python
ftc_requirements = {
    'id': 'ftc-disclosure',
    'name': 'FTC Disclosure Requirements',
    'description': 'Federal Trade Commission requirements for affiliate disclosures',
    'requirement_type': 'required_element',
    'jurisdiction': 'us',
    'platform': 'all',
    'required_elements': [
        {
            'name': 'Clear Disclosure',
            'description': 'Clear and conspicuous disclosure of affiliate relationship',
            'pattern': r'(affiliate|commission|compensated|paid|sponsored)'
        },
        {
            'name': 'Placement',
            'description': 'Disclosure must be placed near the affiliate link or at the beginning of the content',
            'pattern': None  # Cannot be checked with regex alone
        }
    ]
}
```

### ASA (Advertising Standards Authority)

The ASA requires clear identification of affiliate content in the UK:

```python
asa_requirements = {
    'id': 'asa-disclosure',
    'name': 'ASA Disclosure Requirements',
    'description': 'Advertising Standards Authority requirements for affiliate disclosures',
    'requirement_type': 'required_element',
    'jurisdiction': 'uk',
    'platform': 'all',
    'required_elements': [
        {
            'name': 'Clear Identification',
            'description': 'Clear identification of affiliate content',
            'pattern': r'(affiliate|commission|ad|advert|advertorial)'
        }
    ]
}
```

### Platform-Specific Requirements

Different platforms have specific requirements for affiliate disclosures:

```python
twitter_requirements = {
    'id': 'twitter-disclosure',
    'name': 'Twitter Disclosure Requirements',
    'description': 'Twitter-specific requirements for affiliate disclosures',
    'requirement_type': 'required_element',
    'jurisdiction': 'global',
    'platform': 'twitter',
    'required_elements': [
        {
            'name': 'Hashtag',
            'description': 'Use of #ad, #affiliate, or #sponsored hashtag',
            'pattern': r'#(ad|affiliate|sponsored)'
        }
    ]
}

reddit_requirements = {
    'id': 'reddit-disclosure',
    'name': 'Reddit Disclosure Requirements',
    'description': 'Reddit-specific requirements for affiliate disclosures',
    'requirement_type': 'required_element',
    'jurisdiction': 'global',
    'platform': 'reddit',
    'required_elements': [
        {
            'name': 'Bracket Disclosure',
            'description': 'Use of [Affiliate Link] or similar disclosure',
            'pattern': r'\[(affiliate|sponsored|ad)\s*(link)?\]'
        }
    ]
}
```

## Disclosure Templates

The system includes several disclosure templates for different platforms:

```python
disclosure_templates = [
    # Standard web disclosure
    {
        'name': 'Standard Web Disclosure',
        'description': 'Standard disclosure for web content',
        'template_type': 'disclosure',
        'jurisdiction': 'global',
        'platform': 'all',
        'content': 'This content contains affiliate links. We may earn a commission when you click on these links.',
        'variables': {}
    },
    
    # Detailed web disclosure
    {
        'name': 'Detailed Web Disclosure',
        'description': 'Detailed disclosure for web content',
        'template_type': 'disclosure',
        'jurisdiction': 'global',
        'platform': 'all',
        'content': 'Disclosure: This content contains affiliate links. When you purchase through these links, we may earn an affiliate commission, at no additional cost to you. This helps support our content creation. Learn more about our affiliate disclosure.',
        'variables': {}
    },
    
    # Twitter disclosure
    {
        'name': 'Twitter Disclosure',
        'description': 'Compact disclosure for Twitter',
        'template_type': 'disclosure',
        'jurisdiction': 'global',
        'platform': 'twitter',
        'content': 'Contains affiliate links. We may earn a commission from purchases. #ad',
        'variables': {}
    },
    
    # Reddit disclosure
    {
        'name': 'Reddit Disclosure',
        'description': 'Disclosure for Reddit posts',
        'template_type': 'disclosure',
        'jurisdiction': 'global',
        'platform': 'reddit',
        'content': '[Affiliate links] We may earn a commission from purchases made through these links.',
        'variables': {}
    },
    
    # Blog disclosure
    {
        'name': 'Blog Disclosure',
        'description': 'Disclosure for blog posts',
        'template_type': 'disclosure',
        'jurisdiction': 'global',
        'platform': 'blog',
        'content': 'Disclosure: This post contains affiliate links. We may receive a commission for purchases made through these links.',
        'variables': {}
    },
    
    # Email disclosure
    {
        'name': 'Email Disclosure',
        'description': 'Disclosure for email content',
        'template_type': 'disclosure',
        'jurisdiction': 'global',
        'platform': 'email',
        'content': 'This email contains affiliate links. As an affiliate, we earn from qualifying purchases.',
        'variables': {}
    },
    
    # US FTC disclosure
    {
        'name': 'US FTC Disclosure',
        'description': 'Disclosure compliant with US FTC guidelines',
        'template_type': 'disclosure',
        'jurisdiction': 'us',
        'platform': 'all',
        'content': 'Disclosure: This content contains affiliate links, which means we may receive a commission if you click on a link and purchase something that we have recommended. While clicking these links won\'t cost you any extra money, they will help us keep this site up and running. Thank you for your support!',
        'variables': {}
    },
    
    # UK ASA disclosure
    {
        'name': 'UK ASA Disclosure',
        'description': 'Disclosure compliant with UK ASA guidelines',
        'template_type': 'disclosure',
        'jurisdiction': 'uk',
        'platform': 'all',
        'content': 'AD | This content contains affiliate links. We may earn a commission when you make a purchase through these links, at no additional cost to you.',
        'variables': {}
    }
]
```

## Integration with Widget System

The compliance system integrates with the widget system to ensure proper disclosures:

```javascript
// Integration with widget system
class WidgetRenderer {
  // ... other methods ...
  
  renderDisclosure(disclosureType, platform, jurisdiction) {
    // Get appropriate disclosure from the compliance system
    return fetch(`/api/compliance/disclosure?type=${disclosureType}&platform=${platform}&jurisdiction=${jurisdiction}`)
      .then(response => response.json())
      .then(data => {
        return `<div class="affiliate-disclosure">${data.disclosure}</div>`;
      })
      .catch(error => {
        console.error('Error fetching disclosure:', error);
        // Fallback to default disclosure
        return `<div class="affiliate-disclosure">This content contains affiliate links. We may earn a commission when you click on these links.</div>`;
      });
  }
}
```

## Compliance Monitoring and Reporting

The system includes tools for monitoring and reporting on compliance:

### Compliance Dashboard

```javascript
// Compliance dashboard component
class ComplianceDashboard extends React.Component {
  constructor(props) {
    super(props);
    this.state = {
      complianceRate: 0,
      totalChecks: 0,
      compliantCount: 0,
      nonCompliantCount: 0,
      missingElements: {},
      prohibitedElements: {},
      startDate: new Date(Date.now() - 30 * 24 * 60 * 60 * 1000), // 30 days ago
      endDate: new Date(),
      platform: 'all',
      jurisdiction: 'global'
    };
  }
  
  componentDidMount() {
    this.fetchComplianceReport();
  }
  
  fetchComplianceReport() {
    const { startDate, endDate, platform, jurisdiction } = this.state;
    
    fetch(`/api/compliance/report?start_date=${startDate.toISOString()}&end_date=${endDate.toISOString()}&platform=${platform}&jurisdiction=${jurisdiction}`)
      .then(response => response.json())
      .then(data => {
        this.setState({
          complianceRate: data.compliance_rate,
          totalChecks: data.total_checks,
          compliantCount: data.compliant_count,
          nonCompliantCount: data.non_compliant_count,
          missingElements: data.missing_elements,
          prohibitedElements: data.prohibited_elements
        });
      })
      .catch(error => {
        console.error('Error fetching compliance report:', error);
      });
  }
  
  render() {
    const { complianceRate, totalChecks, compliantCount, nonCompliantCount, missingElements, prohibitedElements } = this.state;
    
    return (
      <div className="compliance-dashboard">
        <h2>Compliance Dashboard</h2>
        
        <div className="compliance-filters">
          {/* Date range, platform, and jurisdiction filters */}
        </div>
        
        <div className="compliance-summary">
          <div className="compliance-metric">
            <h3>Compliance Rate</h3>
            <div className="compliance-value">{complianceRate.toFixed(2)}%</div>
          </div>
          
          <div className="compliance-metric">
            <h3>Total Checks</h3>
            <div className="compliance-value">{totalChecks}</div>
          </div>
          
          <div className="compliance-metric">
            <h3>Compliant</h3>
            <div className="compliance-value">{compliantCount}</div>
          </div>
          
          <div className="compliance-metric">
            <h3>Non-Compliant</h3>
            <div className="compliance-value">{nonCompliantCount}</div>
          </div>
        </div>
        
        <div className="compliance-issues">
          <div className="missing-elements">
            <h3>Missing Elements</h3>
            <ul>
              {Object.entries(missingElements).map(([element, count]) => (
                <li key={element}>
                  {element}: {count} occurrences
                </li>
              ))}
            </ul>
          </div>
          
          <div className="prohibited-elements">
            <h3>Prohibited Elements</h3>
            <ul>
              {Object.entries(prohibitedElements).map(([element, count]) => (
                <li key={element}>
                  {element}: {count} occurrences
                </li>
              ))}
            </ul>
          </div>
        </div>
      </div>
    );
  }
}
```

## Best Practices

### Disclosure Placement

1. **Proximity**: Place disclosures close to affiliate links
2. **Visibility**: Ensure disclosures are clearly visible
3. **Readability**: Use clear, simple language
4. **Consistency**: Use consistent disclosure formats

### Disclosure Content

1. **Clarity**: Clearly state the affiliate relationship
2. **Transparency**: Explain how you earn commissions
3. **Specificity**: Be specific about the nature of the relationship
4. **Completeness**: Include all required elements

### Compliance Monitoring

1. **Regular Checks**: Perform regular compliance checks
2. **Automated Scanning**: Use automated tools to scan content
3. **Manual Reviews**: Conduct periodic manual reviews
4. **Documentation**: Maintain records of compliance efforts

## Related Documentation

- [Affiliate Marketing System](./02-affiliate-marketing-system.md)
- [Widget System](./04-widget-system.md)
- [API Reference](../03-api-reference/02-endpoints-reference.md)
- [User Manual](../07-user-guides/01-user-manual.md)