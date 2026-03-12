/**
 * Sprint 1 UAT - API Health Checks
 * 
 * Validates that the API is running and responding correctly:
 * - Health check endpoint
 * - Status endpoint
 * - Error handling
 * - Response formats
 * 
 * Related:
 * - Architecture: docs/specs/architecture_gcp.md
 * - Roadmap: Sprint 1 acceptance criteria
 */

const request = require('supertest');

const API_BASE_URL = process.env.API_BASE_URL || 'http://localhost:8080';

describe('API Health Checks', () => {
  
  describe('GET /health', () => {
    it('returns 200 status code', async () => {
      const response = await request(API_BASE_URL)
        .get('/health')
        .expect(200);
    });

    it('returns correct JSON format', async () => {
      const response = await request(API_BASE_URL)
        .get('/health')
        .expect('Content-Type', /json/);
      
      expect(response.body).toHaveProperty('status');
      expect(response.body.status).toBe('ok');
    });
  });

  describe('GET /api/v1/status', () => {
    it('returns system information', async () => {
      const response = await request(API_BASE_URL)
        .get('/api/v1/status')
        .expect(200);
      
      expect(response.body).toHaveProperty('status');
      expect(response.body).toHaveProperty('environment');
      expect(response.body).toHaveProperty('version');
    });

    it('includes database connectivity status', async () => {
      const response = await request(API_BASE_URL)
        .get('/api/v1/status')
        .expect(200);
      
      // Status should be 'running' if database is accessible
      expect(response.body.status).toBe('running');
    });
  });

  describe('Error Handling', () => {
    it('returns 404 for invalid routes', async () => {
      const response = await request(API_BASE_URL)
        .get('/api/v1/nonexistent-endpoint')
        .expect(404);
    });
  });
});
