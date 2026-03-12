/**
 * Sprint 1 UAT - Authentication Tokens
 * 
 * Validates token generation and validation:
 * - Admin token generation (256-bit entropy)
 * - Admin token hashing (bcrypt)
 * - Admin token validation
 * - Session token generation (JWT)
 * - Session token validation
 * - Token expiration
 * 
 * Related:
 * - Functional Spec: Section 6.3 (Admin Link Security)
 * - Functional Spec: Section 7.5 (Session Persistence)
 */

const request = require('supertest');

const API_BASE_URL = process.env.API_BASE_URL || 'http://localhost:8080';

describe('Authentication Tokens', () => {
  
  describe('Admin Tokens', () => {
    let adminToken;
    let adminTokenHash;
    
    it('generates admin token with sufficient entropy', async () => {
      const response = await request(API_BASE_URL)
        .post('/api/v1/auth/admin-token/generate')
        .expect(200);
      
      adminToken = response.body.token;
      adminTokenHash = response.body.token_hash;
      
      // Token should be at least 32 characters (256 bits)
      expect(adminToken).toBeDefined();
      expect(adminToken.length).toBeGreaterThanOrEqual(32);
      
      // Token should be alphanumeric
      expect(adminToken).toMatch(/^[a-zA-Z0-9]+$/);
    });

    it('hashes admin token with bcrypt', async () => {
      // Hash should start with bcrypt prefix
      expect(adminTokenHash).toBeDefined();
      expect(adminTokenHash).toMatch(/^\$2[aby]\$/);
    });

    it('validates correct admin token', async () => {
      const response = await request(API_BASE_URL)
        .post('/api/v1/auth/admin-token/validate')
        .send({
          token: adminToken,
          token_hash: adminTokenHash
        })
        .expect(200);
      
      expect(response.body.valid).toBe(true);
    });

    it('rejects incorrect admin token', async () => {
      const response = await request(API_BASE_URL)
        .post('/api/v1/auth/admin-token/validate')
        .send({
          token: 'wrong-token-12345678901234567890',
          token_hash: adminTokenHash
        })
        .expect(200);
      
      expect(response.body.valid).toBe(false);
    });
  });

  describe('Session Tokens', () => {
    let sessionToken;
    const testParticipantId = 'test-participant-123';
    
    it('generates JWT session token with participant ID', async () => {
      const response = await request(API_BASE_URL)
        .post('/api/v1/auth/session-token/generate')
        .send({
          participant_id: testParticipantId,
          sprint_id: 'test-sprint-123'
        })
        .expect(200);
      
      sessionToken = response.body.token;
      
      // JWT should have 3 parts separated by dots
      expect(sessionToken).toBeDefined();
      expect(sessionToken.split('.')).toHaveLength(3);
    });

    it('validates correct session token', async () => {
      const response = await request(API_BASE_URL)
        .post('/api/v1/auth/session-token/validate')
        .send({
          token: sessionToken
        })
        .expect(200);
      
      expect(response.body.valid).toBe(true);
      expect(response.body.participant_id).toBe(testParticipantId);
    });

    it('rejects tampered session token', async () => {
      // Tamper with the token by changing a character
      const tamperedToken = sessionToken.slice(0, -5) + 'XXXXX';
      
      const response = await request(API_BASE_URL)
        .post('/api/v1/auth/session-token/validate')
        .send({
          token: tamperedToken
        })
        .expect(200);
      
      expect(response.body.valid).toBe(false);
    });

    it('rejects expired session token', async () => {
      // Generate a token that expires immediately
      const response = await request(API_BASE_URL)
        .post('/api/v1/auth/session-token/generate')
        .send({
          participant_id: testParticipantId,
          sprint_id: 'test-sprint-123',
          expires_in_seconds: -1 // Already expired
        })
        .expect(200);
      
      const expiredToken = response.body.token;
      
      const validateResponse = await request(API_BASE_URL)
        .post('/api/v1/auth/session-token/validate')
        .send({
          token: expiredToken
        })
        .expect(200);
      
      expect(validateResponse.body.valid).toBe(false);
      expect(validateResponse.body.error).toMatch(/expired/i);
    });
  });
});
