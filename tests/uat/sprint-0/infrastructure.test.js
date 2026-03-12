const { CloudRunClient } = require('@google-cloud/run').v2;
const { InstancesClient } = require('@google-cloud/sql').v1;
const { ComputeClient } = require('@google-cloud/compute');

const projectId = process.env.GCP_PROJECT_ID || 'weighin-sprint-staging';
const region = process.env.GCP_REGION || 'us-central1';
const environment = process.env.ENVIRONMENT || 'staging';

describe('Infrastructure Validation', () => {
  let cloudRunClient;
  let sqlClient;
  let computeClient;

  beforeAll(() => {
    cloudRunClient = new CloudRunClient();
    sqlClient = new InstancesClient();
    computeClient = new ComputeClient();
  });

  describe('Cloud Run Services', () => {
    test('Backend service exists and is running', async () => {
      const serviceName = `weighin-backend-${environment}`;
      const parent = `projects/${projectId}/locations/${region}`;
      
      const [services] = await cloudRunClient.listServices({ parent });
      const backendService = services.find(s => s.name.includes(serviceName));
      
      expect(backendService).toBeDefined();
      expect(backendService.uri).toBeTruthy();
    });

    test('Frontend service exists and is running', async () => {
      const serviceName = `weighin-frontend-${environment}`;
      const parent = `projects/${projectId}/locations/${region}`;
      
      const [services] = await cloudRunClient.listServices({ parent });
      const frontendService = services.find(s => s.name.includes(serviceName));
      
      expect(frontendService).toBeDefined();
      expect(frontendService.uri).toBeTruthy();
    });

    test('Backend service has correct min/max instances', async () => {
      const serviceName = `weighin-backend-${environment}`;
      const parent = `projects/${projectId}/locations/${region}`;
      
      const [services] = await cloudRunClient.listServices({ parent });
      const backendService = services.find(s => s.name.includes(serviceName));
      
      const annotations = backendService.template.metadata.annotations;
      const minScale = parseInt(annotations['autoscaling.knative.dev/minScale']);
      const maxScale = parseInt(annotations['autoscaling.knative.dev/maxScale']);
      
      if (environment === 'production') {
        expect(minScale).toBeGreaterThanOrEqual(2);
        expect(maxScale).toBeGreaterThanOrEqual(100);
      } else {
        expect(maxScale).toBeGreaterThanOrEqual(20);
      }
    });
  });

  describe('Cloud SQL', () => {
    test('Database instance exists and is running', async () => {
      const instanceName = `weighin-db-${environment}`;
      const parent = `projects/${projectId}`;
      
      const [instances] = await sqlClient.list({ project: projectId });
      const dbInstance = instances.find(i => i.name === instanceName);
      
      expect(dbInstance).toBeDefined();
      expect(dbInstance.state).toBe('RUNNABLE');
    });

    test('Database has correct tier', async () => {
      const instanceName = `weighin-db-${environment}`;
      
      const [instances] = await sqlClient.list({ project: projectId });
      const dbInstance = instances.find(i => i.name === instanceName);
      
      expect(dbInstance.settings.tier).toBeTruthy();
      if (environment === 'production') {
        expect(dbInstance.settings.tier).toContain('custom-2');
      }
    });

    test('Database has backups enabled', async () => {
      const instanceName = `weighin-db-${environment}`;
      
      const [instances] = await sqlClient.list({ project: projectId });
      const dbInstance = instances.find(i => i.name === instanceName);
      
      expect(dbInstance.settings.backupConfiguration.enabled).toBe(true);
      expect(dbInstance.settings.backupConfiguration.startTime).toBeTruthy();
    });

    test('Database has private IP only', async () => {
      const instanceName = `weighin-db-${environment}`;
      
      const [instances] = await sqlClient.list({ project: projectId });
      const dbInstance = instances.find(i => i.name === instanceName);
      
      expect(dbInstance.settings.ipConfiguration.ipv4Enabled).toBe(false);
      expect(dbInstance.settings.ipConfiguration.privateNetwork).toBeTruthy();
    });
  });

  describe('Networking', () => {
    test('VPC network exists', async () => {
      const networkName = `weighin-network-${environment}`;
      
      const [networks] = await computeClient.networks.list({
        project: projectId,
      });
      
      const network = networks.find(n => n.name === networkName);
      expect(network).toBeDefined();
    });

    test('Subnet exists with correct CIDR', async () => {
      const subnetName = `weighin-subnet-${environment}`;
      
      const [subnets] = await computeClient.subnetworks.list({
        project: projectId,
        region: region,
      });
      
      const subnet = subnets.find(s => s.name === subnetName);
      expect(subnet).toBeDefined();
      expect(subnet.ipCidrRange).toBe('10.0.0.0/24');
    });
  });

  describe('Security', () => {
    test('Cloud Armor security policy exists', async () => {
      const policyName = `weighin-security-policy-${environment}`;
      
      const [policies] = await computeClient.securityPolicies.list({
        project: projectId,
      });
      
      const policy = policies.find(p => p.name === policyName);
      expect(policy).toBeDefined();
    });

    test('Security policy has rate limiting rule', async () => {
      const policyName = `weighin-security-policy-${environment}`;
      
      const [policies] = await computeClient.securityPolicies.list({
        project: projectId,
      });
      
      const policy = policies.find(p => p.name === policyName);
      const rateLimitRule = policy.rules.find(r => r.action === 'rate_based_ban');
      
      expect(rateLimitRule).toBeDefined();
    });

    test('Security policy has XSS protection', async () => {
      const policyName = `weighin-security-policy-${environment}`;
      
      const [policies] = await computeClient.securityPolicies.list({
        project: projectId,
      });
      
      const policy = policies.find(p => p.name === policyName);
      const xssRule = policy.rules.find(r => 
        r.match?.expr?.expression?.includes('xss-stable')
      );
      
      expect(xssRule).toBeDefined();
    });
  });
});
