/**
 * Sprint 1 UAT - Firestore Schema Validation
 * 
 * Validates that the Firestore database structure matches the specification:
 * - Collections exist and are accessible
 * - Document structure matches schema
 * - Required fields are present
 * - Data types are correct
 * - Subcollections are properly configured
 * 
 * Related:
 * - Firestore Data Model: docs/FIRESTORE_DATA_MODEL.md
 * - Functional Spec: Section 15 (Data Model Summary)
 */

const admin = require('firebase-admin');

// Initialize Firebase Admin SDK
let db;

function initializeFirestore() {
  if (!admin.apps.length) {
    const projectId = process.env.GCP_PROJECT_ID || 'weigh-in-link';
    
    // Check if running against emulator or production
    if (process.env.FIRESTORE_EMULATOR_HOST) {
      admin.initializeApp({
        projectId: projectId
      });
    } else {
      // Production - use service account or application default credentials
      const serviceAccount = process.env.GOOGLE_APPLICATION_CREDENTIALS;
      if (serviceAccount) {
        admin.initializeApp({
          credential: admin.credential.cert(require(serviceAccount)),
          projectId: projectId
        });
      } else {
        // Use application default credentials with explicit project
        admin.initializeApp({
          credential: admin.credential.applicationDefault(),
          projectId: projectId
        });
      }
    }
  }
  db = admin.firestore();
  return db;
}

// Helper to create test sprint
async function createTestSprint() {
  const sprintRef = db.collection('sprints').doc();
  await sprintRef.set({
    title: 'Test Sprint',
    welcome_message: 'Welcome to test sprint',
    starts_at: admin.firestore.Timestamp.now(),
    ends_at: admin.firestore.Timestamp.fromDate(new Date(Date.now() + 7 * 24 * 60 * 60 * 1000)),
    support_budget: 5,
    email_verification_required: false,
    admin_token_hash: 'test-hash',
    is_archived: false,
    created_at: admin.firestore.Timestamp.now(),
    updated_at: admin.firestore.Timestamp.now()
  });
  return sprintRef.id;
}

// Helper to validate document structure
function validateDocumentStructure(doc, requiredFields) {
  const data = doc.data();
  const missingFields = requiredFields.filter(field => !(field in data));
  return { valid: missingFields.length === 0, missingFields, data };
}

describe('Firestore Schema Validation', () => {
  let testSprintId;
  
  beforeAll(async () => {
    db = initializeFirestore();
  });
  
  afterAll(async () => {
    // Cleanup test data
    if (testSprintId) {
      await db.collection('sprints').doc(testSprintId).delete();
    }
    await admin.app().delete();
  });

  describe('Sprint Collection', () => {
    
    it('can create sprint document', async () => {
      testSprintId = await createTestSprint();
      expect(testSprintId).toBeDefined();
      expect(typeof testSprintId).toBe('string');
    });

    it('sprint document has required fields', async () => {
      const sprintDoc = await db.collection('sprints').doc(testSprintId).get();
      const requiredFields = [
        'title', 'welcome_message', 'starts_at', 'ends_at', 
        'support_budget', 'admin_token_hash', 'is_archived',
        'created_at', 'updated_at'
      ];
      const { valid, missingFields } = validateDocumentStructure(sprintDoc, requiredFields);
      expect(valid).toBe(true);
      if (!valid) {
        console.error('Missing fields:', missingFields);
      }
    });

    it('sprint fields have correct types', async () => {
      const sprintDoc = await db.collection('sprints').doc(testSprintId).get();
      const data = sprintDoc.data();
      
      expect(typeof data.title).toBe('string');
      expect(typeof data.welcome_message).toBe('string');
      expect(data.starts_at).toBeInstanceOf(admin.firestore.Timestamp);
      expect(data.ends_at).toBeInstanceOf(admin.firestore.Timestamp);
      expect(typeof data.support_budget).toBe('number');
      expect(typeof data.admin_token_hash).toBe('string');
      expect(typeof data.is_archived).toBe('boolean');
    });

    it('support_budget is within valid range (1-10)', async () => {
      const sprintDoc = await db.collection('sprints').doc(testSprintId).get();
      const data = sprintDoc.data();
      expect(data.support_budget).toBeGreaterThanOrEqual(1);
      expect(data.support_budget).toBeLessThanOrEqual(10);
    });
  });

  describe('Participants Subcollection', () => {
    let testParticipantId;
    
    it('can create participant document', async () => {
      const participantRef = db.collection('sprints').doc(testSprintId)
        .collection('participants').doc();
      
      await participantRef.set({
        name: 'Test User',
        email: 'test@example.com',
        email_verified: false,
        pseudonym: 'TestPseudonym',
        fingerprint_hash: 'test-fingerprint-hash',
        session_token: 'test-session-token',
        created_at: admin.firestore.Timestamp.now(),
        last_seen_at: admin.firestore.Timestamp.now(),
        is_revealed: false
      });
      
      testParticipantId = participantRef.id;
      expect(testParticipantId).toBeDefined();
    });

    it('participant document has required fields', async () => {
      const participantDoc = await db.collection('sprints').doc(testSprintId)
        .collection('participants').doc(testParticipantId).get();
      
      const requiredFields = [
        'name', 'pseudonym', 'fingerprint_hash', 'session_token',
        'created_at', 'last_seen_at', 'is_revealed'
      ];
      const { valid, missingFields } = validateDocumentStructure(participantDoc, requiredFields);
      expect(valid).toBe(true);
    });

    afterAll(async () => {
      if (testParticipantId) {
        await db.collection('sprints').doc(testSprintId)
          .collection('participants').doc(testParticipantId).delete();
      }
    });
  });

  describe('Topics Subcollection', () => {
    let testTopicId;
    let testParticipantId;
    
    beforeAll(async () => {
      // Create a participant first
      const participantRef = db.collection('sprints').doc(testSprintId)
        .collection('participants').doc();
      await participantRef.set({
        name: 'Topic Creator',
        pseudonym: 'Creator',
        fingerprint_hash: 'creator-hash',
        session_token: 'creator-token',
        created_at: admin.firestore.Timestamp.now(),
        last_seen_at: admin.firestore.Timestamp.now(),
        is_revealed: false
      });
      testParticipantId = participantRef.id;
    });
    
    it('can create topic document', async () => {
      const topicRef = db.collection('sprints').doc(testSprintId)
        .collection('topics').doc();
      
      await topicRef.set({
        participant_id: testParticipantId,
        body: 'This is a test topic with enough characters to meet the minimum length requirement of 200 characters. We need to make sure this body is long enough to pass validation. Adding more text here to ensure we meet the requirement.',
        support_count: 0,
        is_archived: false,
        is_removed: false,
        created_at: admin.firestore.Timestamp.now(),
        updated_at: admin.firestore.Timestamp.now(),
        last_activity_at: admin.firestore.Timestamp.now()
      });
      
      testTopicId = topicRef.id;
      expect(testTopicId).toBeDefined();
    });

    it('topic document has required fields', async () => {
      const topicDoc = await db.collection('sprints').doc(testSprintId)
        .collection('topics').doc(testTopicId).get();
      
      const requiredFields = [
        'participant_id', 'body', 'support_count', 'is_archived',
        'is_removed', 'created_at', 'updated_at', 'last_activity_at'
      ];
      const { valid, missingFields } = validateDocumentStructure(topicDoc, requiredFields);
      expect(valid).toBe(true);
    });

    it('topic body meets length requirements (200-500 chars)', async () => {
      const topicDoc = await db.collection('sprints').doc(testSprintId)
        .collection('topics').doc(testTopicId).get();
      const data = topicDoc.data();
      
      expect(data.body.length).toBeGreaterThanOrEqual(200);
      expect(data.body.length).toBeLessThanOrEqual(500);
    });

    afterAll(async () => {
      if (testTopicId) {
        await db.collection('sprints').doc(testSprintId)
          .collection('topics').doc(testTopicId).delete();
      }
      if (testParticipantId) {
        await db.collection('sprints').doc(testSprintId)
          .collection('participants').doc(testParticipantId).delete();
      }
    });
  });

  describe('Support Allocations Subcollection', () => {
    let testTopicId;
    let testParticipantId;
    
    beforeAll(async () => {
      // Create participant and topic
      const participantRef = db.collection('sprints').doc(testSprintId)
        .collection('participants').doc();
      await participantRef.set({
        name: 'Supporter',
        pseudonym: 'Supporter',
        fingerprint_hash: 'supporter-hash',
        session_token: 'supporter-token',
        created_at: admin.firestore.Timestamp.now(),
        last_seen_at: admin.firestore.Timestamp.now(),
        is_revealed: false
      });
      testParticipantId = participantRef.id;
      
      const topicRef = db.collection('sprints').doc(testSprintId)
        .collection('topics').doc();
      await topicRef.set({
        participant_id: testParticipantId,
        body: 'Test topic for support allocation with minimum 200 characters. This topic will be used to test the support allocation subcollection structure and validation. We need enough text to meet the character requirement.',
        support_count: 0,
        is_archived: false,
        is_removed: false,
        created_at: admin.firestore.Timestamp.now(),
        updated_at: admin.firestore.Timestamp.now(),
        last_activity_at: admin.firestore.Timestamp.now()
      });
      testTopicId = topicRef.id;
    });
    
    it('can create support allocation document', async () => {
      const allocationRef = db.collection('sprints').doc(testSprintId)
        .collection('topics').doc(testTopicId)
        .collection('support_allocations').doc(testParticipantId);
      
      await allocationRef.set({
        support_count: 1,
        created_at: admin.firestore.Timestamp.now(),
        updated_at: admin.firestore.Timestamp.now()
      });
      
      const doc = await allocationRef.get();
      expect(doc.exists).toBe(true);
    });

    it('support_count is within valid range (1-2)', async () => {
      const allocationDoc = await db.collection('sprints').doc(testSprintId)
        .collection('topics').doc(testTopicId)
        .collection('support_allocations').doc(testParticipantId).get();
      
      const data = allocationDoc.data();
      expect(data.support_count).toBeGreaterThanOrEqual(1);
      expect(data.support_count).toBeLessThanOrEqual(2);
    });

    afterAll(async () => {
      if (testTopicId && testParticipantId) {
        await db.collection('sprints').doc(testSprintId)
          .collection('topics').doc(testTopicId)
          .collection('support_allocations').doc(testParticipantId).delete();
      }
      if (testTopicId) {
        await db.collection('sprints').doc(testSprintId)
          .collection('topics').doc(testTopicId).delete();
      }
      if (testParticipantId) {
        await db.collection('sprints').doc(testSprintId)
          .collection('participants').doc(testParticipantId).delete();
      }
    });
  });

  describe('Reports Subcollection', () => {
    
    it('can create report document', async () => {
      const reportRef = db.collection('sprints').doc(testSprintId)
        .collection('reports').doc();
      
      await reportRef.set({
        reporter_participant_id: 'test-reporter-id',
        target_type: 'topic',
        target_id: 'test-target-id',
        reason_code: 'spam',
        is_resolved: false,
        created_at: admin.firestore.Timestamp.now()
      });
      
      const reportId = reportRef.id;
      expect(reportId).toBeDefined();
      
      // Cleanup
      await reportRef.delete();
    });

    it('target_type is valid enum value', async () => {
      const reportRef = db.collection('sprints').doc(testSprintId)
        .collection('reports').doc();
      
      await reportRef.set({
        reporter_participant_id: 'test-reporter-id',
        target_type: 'note',
        target_id: 'test-target-id',
        reason_code: 'inappropriate',
        is_resolved: false,
        created_at: admin.firestore.Timestamp.now()
      });
      
      const doc = await reportRef.get();
      const data = doc.data();
      expect(['topic', 'note']).toContain(data.target_type);
      
      // Cleanup
      await reportRef.delete();
    });
  });

  describe('Fingerprint Logs Subcollection', () => {
    
    it('can create fingerprint log document', async () => {
      const logRef = db.collection('sprints').doc(testSprintId)
        .collection('fingerprint_logs').doc();
      
      await logRef.set({
        fingerprint_hash: 'test-fingerprint-hash',
        fingerprint_details: {
          userAgent: 'Mozilla/5.0',
          screenResolution: '1920x1080',
          timezone: 'UTC'
        },
        attempt_count: 1,
        created_at: admin.firestore.Timestamp.now()
      });
      
      const logId = logRef.id;
      expect(logId).toBeDefined();
      
      // Cleanup
      await logRef.delete();
    });

    it('fingerprint_details is a map/object', async () => {
      const logRef = db.collection('sprints').doc(testSprintId)
        .collection('fingerprint_logs').doc();
      
      await logRef.set({
        fingerprint_hash: 'test-hash-2',
        fingerprint_details: {
          browser: 'Chrome',
          platform: 'Linux'
        },
        attempt_count: 1,
        created_at: admin.firestore.Timestamp.now()
      });
      
      const doc = await logRef.get();
      const data = doc.data();
      expect(typeof data.fingerprint_details).toBe('object');
      expect(data.fingerprint_details).not.toBeNull();
      
      // Cleanup
      await logRef.delete();
    });
  });
});
