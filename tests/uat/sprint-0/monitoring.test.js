const { DashboardsServiceClient, AlertPolicyServiceClient, UptimeCheckServiceClient } = require('@google-cloud/monitoring');

const projectId = process.env.GCP_PROJECT_ID || 'weighin-sprint-staging';
const environment = process.env.ENVIRONMENT || 'staging';

describe('Monitoring & Alerting', () => {
  let dashboardClient;
  let alertClient;
  let uptimeClient;

  beforeAll(() => {
    dashboardClient = new DashboardsServiceClient();
    alertClient = new AlertPolicyServiceClient();
    uptimeClient = new UptimeCheckServiceClient();
  });

  describe('Dashboards', () => {
    test('Main monitoring dashboard exists', async () => {
      const parent = `projects/${projectId}`;
      const [dashboards] = await dashboardClient.listDashboards({ parent });
      
      const mainDashboard = dashboards.find(d => 
        d.displayName.includes('Weigh-In Sprint') && 
        d.displayName.includes(environment)
      );
      
      expect(mainDashboard).toBeDefined();
    });

    test('Dashboard has required widgets', async () => {
      const parent = `projects/${projectId}`;
      const [dashboards] = await dashboardClient.listDashboards({ parent });
      
      const mainDashboard = dashboards.find(d => 
        d.displayName.includes('Weigh-In Sprint') && 
        d.displayName.includes(environment)
      );
      
      const dashboardJson = JSON.parse(mainDashboard.dashboardJson || '{}');
      const tiles = dashboardJson.mosaicLayout?.tiles || [];
      
      expect(tiles.length).toBeGreaterThan(0);
      
      const widgetTitles = tiles.map(t => t.widget?.title).filter(Boolean);
      expect(widgetTitles).toContain('Backend Request Rate');
      expect(widgetTitles).toContain('Backend Error Rate');
    });
  });

  describe('Alert Policies', () => {
    test('High error rate alert exists', async () => {
      const parent = `projects/${projectId}`;
      const [policies] = await alertClient.listAlertPolicies({ name: parent });
      
      const errorRateAlert = policies.find(p => 
        p.displayName.includes('High Error Rate') && 
        p.displayName.includes(environment)
      );
      
      expect(errorRateAlert).toBeDefined();
      expect(errorRateAlert.enabled).toBe(true);
    });

    test('High latency alert exists', async () => {
      const parent = `projects/${projectId}`;
      const [policies] = await alertClient.listAlertPolicies({ name: parent });
      
      const latencyAlert = policies.find(p => 
        p.displayName.includes('High Latency') && 
        p.displayName.includes(environment)
      );
      
      expect(latencyAlert).toBeDefined();
      expect(latencyAlert.enabled).toBe(true);
    });

    test('High database CPU alert exists', async () => {
      const parent = `projects/${projectId}`;
      const [policies] = await alertClient.listAlertPolicies({ name: parent });
      
      const dbCpuAlert = policies.find(p => 
        p.displayName.includes('High Database CPU') && 
        p.displayName.includes(environment)
      );
      
      expect(dbCpuAlert).toBeDefined();
      expect(dbCpuAlert.enabled).toBe(true);
    });

    test('Alerts have notification channels configured', async () => {
      const parent = `projects/${projectId}`;
      const [policies] = await alertClient.listAlertPolicies({ name: parent });
      
      const environmentPolicies = policies.filter(p => 
        p.displayName.includes(environment)
      );
      
      environmentPolicies.forEach(policy => {
        expect(policy.notificationChannels.length).toBeGreaterThan(0);
      });
    });
  });

  describe('Uptime Checks', () => {
    test('Backend health check exists', async () => {
      const parent = `projects/${projectId}`;
      const [checks] = await uptimeClient.listUptimeCheckConfigs({ parent });
      
      const backendCheck = checks.find(c => 
        c.displayName.includes('Backend Health Check') && 
        c.displayName.includes(environment)
      );
      
      expect(backendCheck).toBeDefined();
    });

    test('Health check monitors /health endpoint', async () => {
      const parent = `projects/${projectId}`;
      const [checks] = await uptimeClient.listUptimeCheckConfigs({ parent });
      
      const backendCheck = checks.find(c => 
        c.displayName.includes('Backend Health Check') && 
        c.displayName.includes(environment)
      );
      
      expect(backendCheck.httpCheck.path).toBe('/health');
      expect(backendCheck.httpCheck.useSsl).toBe(true);
    });
  });
});
