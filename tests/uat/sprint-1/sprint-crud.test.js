/**
 * Sprint 1 UAT - Sprint CRUD Operations
 * 
 * Validates sprint creation, retrieval, update, and archival:
 * - Sprint creation via API
 * - Sprint document stored in Firestore
 * - Sprint retrieval by ID
 * - Sprint update with admin token
 * - Sprint archival
 * 
 * Related:
 * - Functional Spec: Section 6 (Sprint Setup)
 * - Firestore Data Model: sprints collection
 */

const request = require('supertest');
const admin = require('firebase-admin');

const API_BASE_URL = process.env.API_BASE_URL || 'http://localhost:8080';

let db;

function initializeFirestore() {
  if (!admin.apps.length) {
    const projectId = process.env.GCP_PROJECT_ID || 'weigh-in-link';
    
    if (process.env.FIRESTORE_EMULATOR_HOST) {
      admin.initializeApp({
        projectId: projectId
      });
    } else {
      admin.initializeApp({
        credential: admin.credential.applicationDefault(),
        projectId: projectId
      });
    }
  }
  db = admin.firestore();
  return db;
}

describe('Sprint CRUD Operations', () => {
  let createdSprintId;
  let adminToken;
  
  beforeAll(() => {
    db = initializeFirestore();
  });
  
  afterAll(async () => {
    // Cleanup
    if (createdSprintId) {
      await db.collection('sprints').doc(createdSprintId).delete();
    }
    await admin.app().delete();
  });

  describe('Sprint Creation', () => {
    it('creates sprint with valid data', async () => {
      const sprintData = {
        title: 'Test Sprint for UAT',
        welcome_message: 'Welcome to our test sprint. This is a user acceptance test to validate sprint creation functionality.',
        starts_at: new Date(Date.now() + 24 * 60 * 60 * 1000).toISOString(), // Tomorrow
        ends_at: new Date(Date.now() + 8 * 24 * 60 * 60 * 1000).toISOString(), // 8 days from now
        support_budget: 5,
        email_verification_required: false
      };
      
      const response = await request(API_BASE_URL)
        .post('/api/v1/sprints')
        .send(sprintData)
        .expect(201);
      
      expect(response.body).toHaveProperty('sprint_id');
      expect(response.body).toHaveProperty('admin_token');
      expect(response.body).toHaveProperty('public_url');
      expect(response.body).toHaveProperty('admin_url');
      
      createdSprintId = response.body.sprint_id;
      adminToken = response.body.admin_token;
    });

    it('stores sprint document in Firestore', async () => {
      const sprintDoc = await db.collection('sprints').doc(createdSprintId).get();
      
      expect(sprintDoc.exists).toBe(true);
      
      const data = sprintDoc.data();
      expect(data.title).toBe('Test Sprint for UAT');
      expect(data.support_budget).toBe(5);
      expect(data.is_archived).toBe(false);
    });

    it('validates required fields', async () => {
      const invalidData = {
        title: 'Missing required fields'
        // Missing welcome_message, starts_at, ends_at
      };
      
      const response = await request(API_BASE_URL)
        .post('/api/v1/sprints')
        .send(invalidData)
        .expect(422);
      
      expect(response.body).toHaveProperty('detail');
      expect(Array.isArray(response.body.detail)).toBe(true);
    });

    it('validates date constraints (end after start)', async () => {
      const invalidData = {
        title: 'Invalid Dates',
        welcome_message: 'Test',
        starts_at: new Date(Date.now() + 8 * 24 * 60 * 60 * 1000).toISOString(),
        ends_at: new Date(Date.now() + 1 * 24 * 60 * 60 * 1000).toISOString(), // Before start
        support_budget: 5
      };
      
      const response = await request(API_BASE_URL)
        .post('/api/v1/sprints')
        .send({
          title: 'Invalid dates',
          welcome_message: 'Test',
          starts_at: '2026-01-15T10:00:00Z',
          ends_at: '2026-01-10T10:00:00Z'
        })
        .expect(422);
      
      expect(response.body).toHaveProperty('detail');
      expect(JSON.stringify(response.body.detail)).toMatch(/end.*after.*start/i);
    });
  });

  describe('Sprint Retrieval', () => {
    it('retrieves sprint by ID (public access)', async () => {
      const response = await request(API_BASE_URL)
        .get(`/api/v1/sprints/${createdSprintId}`)
        .expect(200);
      
      expect(response.body).toHaveProperty('sprint_id', createdSprintId);
      expect(response.body).toHaveProperty('title');
      expect(response.body).toHaveProperty('welcome_message');
      
      // Admin token hash should NOT be exposed
      expect(response.body).not.toHaveProperty('admin_token_hash');
    });

    it('returns 404 for non-existent sprint', async () => {
      const response = await request(API_BASE_URL)
        .get('/api/v1/sprints/nonexistent-sprint-id')
        .expect(404);
    });
  });

  describe('Sprint Update', () => {
    it('updates sprint with valid admin token', async () => {
      const updateData = {
        title: 'Updated Test Sprint Title',
        admin_token: adminToken
      };
      
      const response = await request(API_BASE_URL)
        .patch(`/api/v1/sprints/${createdSprintId}`)
        .send(updateData)
        .expect(200);
      
      expect(response.body.title).toBe('Updated Test Sprint Title');
      
      // Verify in Firestore
      const sprintDoc = await db.collection('sprints').doc(createdSprintId).get();
      expect(sprintDoc.data().title).toBe('Updated Test Sprint Title');
    });

    it('rejects update without admin token', async () => {
      const updateData = {
        title: 'Updated without token'
      };
      
      const response = await request(API_BASE_URL)
        .patch(`/api/v1/sprints/${createdSprintId}`)
        .send(updateData)
        .expect(422);
    });

    it('rejects update with invalid admin token', async () => {
      const updateData = {
        title: 'Unauthorized Update',
        admin_token: 'invalid-token-12345678901234567890'
      };
      
      const response = await request(API_BASE_URL)
        .patch(`/api/v1/sprints/${createdSprintId}`)
        .send(updateData)
        .expect(403);
    });
  });

  describe('Sprint Archival', () => {
    it('archives sprint with admin token', async () => {
      const response = await request(API_BASE_URL)
        .post(`/api/v1/sprints/${createdSprintId}/archive`)
        .send({ admin_token: adminToken })
        .expect(200);
      
      expect(response.body.is_archived).toBe(true);
      
      // Verify in Firestore
      const sprintDoc = await db.collection('sprints').doc(createdSprintId).get();
      expect(sprintDoc.data().is_archived).toBe(true);
    });
  });
});
