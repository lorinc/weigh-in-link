# Cost Monitoring & Budget Protection

## Overview
This project has cost-monitoring and runaway cost protection configured via GCP Billing Budgets to prevent unexpected charges.

## Budget Configuration

### Monthly Budget
- **Amount**: 10 EUR per month
- **Currency**: EUR
- **Scope**: Project-wide spending

### Alert Thresholds
The system sends email alerts at the following spending levels:

1. **25% threshold** (2.50 EUR)
   - Early warning when spending reaches 25% of monthly budget
   - Allows time to investigate and adjust resources

2. **50% threshold** (5.00 EUR)
   - Mid-month checkpoint alert
   - Indicates higher-than-expected usage

3. **100% forecasted spend**
   - Alert when GCP predicts spending will exceed budget
   - Based on current usage trends

### Notification Delivery
- Alerts sent to the email address configured in `alert_email` variable
- Notifications include:
  - Current spend amount
  - Percentage of budget consumed
  - Time period covered
  - Link to GCP billing console

## Infrastructure Setup

### Terraform Module
Budget protection is implemented via the billing module:
- **Location**: `infrastructure/terraform/modules/billing/`
- **Resource**: `google_billing_budget`
- **Integration**: Automatically deployed with main infrastructure

### Required Configuration
To deploy the billing budget, you must provide:

```hcl
billing_account = "XXXXXX-XXXXXX-XXXXXX"  # Your GCP billing account ID
```

#### Finding Your Billing Account ID
1. Go to [GCP Console > Billing](https://console.cloud.google.com/billing)
2. Select your billing account
3. Copy the Billing Account ID (format: `XXXXXX-XXXXXX-XXXXXX`)
4. Add it to your `terraform.tfvars` file

### Deployment
The billing budget is deployed automatically when you run:
```bash
terraform apply
```

## Monitoring & Response

### When You Receive an Alert
1. **Check current spending**: Review GCP billing console
2. **Identify cost drivers**: Look for unexpected resource usage
3. **Take action**:
   - Scale down Cloud Run instances if needed
   - Review Firestore read/write operations
   - Check for runaway processes or API calls
   - Disable non-essential services temporarily

### Cost Optimization Tips
- Monitor Cloud Run min/max instances
- Review Firestore query patterns for efficiency
- Use caching to reduce database reads
- Set appropriate Cloud Run concurrency limits
- Clean up unused resources regularly

## Manual Budget Adjustment
To change the budget amount or alert thresholds:

1. Edit `infrastructure/terraform/main.tf`:
```hcl
module "billing" {
  source = "./modules/billing"
  
  budget_amount    = 10              # Change this value
  alert_thresholds = [0.25, 0.50]    # Adjust thresholds (as decimals)
}
```

2. Apply changes:
```bash
cd infrastructure/terraform/environments/<environment>
terraform apply
```

## Additional Resources
- [GCP Billing Budgets Documentation](https://cloud.google.com/billing/docs/how-to/budgets)
- [Cost Management Best Practices](https://cloud.google.com/cost-management)
- Project monitoring dashboard: See `infrastructure/terraform/modules/monitoring/`
