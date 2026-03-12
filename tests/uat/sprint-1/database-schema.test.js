/**
 * Sprint 1 UAT - Database Schema Validation
 * 
 * Validates that the database schema matches the specification:
 * - All tables exist
 * - Columns have correct types and constraints
 * - Foreign keys are properly configured
 * - Indexes are created
 * - Default values are set
 * 
 * Related:
 * - Functional Spec: Section 15 (Data Model Summary)
 * - Architecture: docs/architecture_gcp.md Section 4
 */

const { Pool } = require('pg');

// Database connection
const pool = new Pool({
  connectionString: process.env.DATABASE_URL
});

// Helper to query database
async function query(sql, params = []) {
  const client = await pool.connect();
  try {
    const result = await client.query(sql, params);
    return result;
  } finally {
    client.release();
  }
}

// Helper to check if table exists
async function tableExists(tableName) {
  const result = await query(
    `SELECT EXISTS (
      SELECT FROM information_schema.tables 
      WHERE table_schema = 'public' 
      AND table_name = $1
    )`,
    [tableName]
  );
  return result.rows[0].exists;
}

// Helper to get column info
async function getColumnInfo(tableName, columnName) {
  const result = await query(
    `SELECT 
      column_name,
      data_type,
      character_maximum_length,
      is_nullable,
      column_default
    FROM information_schema.columns
    WHERE table_name = $1 AND column_name = $2`,
    [tableName, columnName]
  );
  return result.rows[0];
}

// Helper to check constraint
async function constraintExists(tableName, constraintName) {
  const result = await query(
    `SELECT EXISTS (
      SELECT FROM information_schema.table_constraints
      WHERE table_name = $1 AND constraint_name = $2
    )`,
    [tableName, constraintName]
  );
  return result.rows[0].exists;
}

describe('Database Schema Validation', () => {
  
  afterAll(async () => {
    await pool.end();
  });

  describe('Sprint Table', () => {
    
    it('table exists', async () => {
      const exists = await tableExists('sprints');
      expect(exists).toBe(true);
    });

    it('has id column (UUID, primary key)', async () => {
      const column = await getColumnInfo('sprints', 'id');
      expect(column).toBeDefined();
      expect(column.data_type).toBe('uuid');
      expect(column.is_nullable).toBe('NO');
    });

    it('has title column (VARCHAR(100), NOT NULL)', async () => {
      const column = await getColumnInfo('sprints', 'title');
      expect(column).toBeDefined();
      expect(column.data_type).toBe('character varying');
      expect(column.character_maximum_length).toBe(100);
      expect(column.is_nullable).toBe('NO');
    });

    it('has welcome_message column (VARCHAR(500), NOT NULL)', async () => {
      const column = await getColumnInfo('sprints', 'welcome_message');
      expect(column).toBeDefined();
      expect(column.data_type).toBe('character varying');
      expect(column.character_maximum_length).toBe(500);
      expect(column.is_nullable).toBe('NO');
    });

    it('has starts_at column (TIMESTAMP, NOT NULL)', async () => {
      const column = await getColumnInfo('sprints', 'starts_at');
      expect(column).toBeDefined();
      expect(column.data_type).toBe('timestamp without time zone');
      expect(column.is_nullable).toBe('NO');
    });

    it('has ends_at column (TIMESTAMP, NOT NULL)', async () => {
      const column = await getColumnInfo('sprints', 'ends_at');
      expect(column).toBeDefined();
      expect(column.data_type).toBe('timestamp without time zone');
      expect(column.is_nullable).toBe('NO');
    });

    it('has support_budget column (INTEGER, DEFAULT 5)', async () => {
      const column = await getColumnInfo('sprints', 'support_budget');
      expect(column).toBeDefined();
      expect(column.data_type).toBe('integer');
      expect(column.column_default).toContain('5');
    });

    it('has admin_token_hash column (VARCHAR(255), NOT NULL)', async () => {
      const column = await getColumnInfo('sprints', 'admin_token_hash');
      expect(column).toBeDefined();
      expect(column.data_type).toBe('character varying');
      expect(column.character_maximum_length).toBe(255);
      expect(column.is_nullable).toBe('NO');
    });

    it('has check constraint on dates (ends_at > starts_at)', async () => {
      const exists = await constraintExists('sprints', 'valid_dates');
      expect(exists).toBe(true);
    });

    it('has check constraint on support_budget (1-10)', async () => {
      const exists = await constraintExists('sprints', 'valid_budget');
      expect(exists).toBe(true);
    });
  });

  describe('Participant Table', () => {
    
    it('table exists', async () => {
      const exists = await tableExists('participants');
      expect(exists).toBe(true);
    });

    it('has foreign key to Sprint', async () => {
      const result = await query(
        `SELECT EXISTS (
          SELECT FROM information_schema.table_constraints tc
          JOIN information_schema.constraint_column_usage ccu
            ON tc.constraint_name = ccu.constraint_name
          WHERE tc.table_name = 'participants'
            AND tc.constraint_type = 'FOREIGN KEY'
            AND ccu.table_name = 'sprints'
        )`
      );
      expect(result.rows[0].exists).toBe(true);
    });

    it('has unique constraint on (sprint_id, fingerprint_hash)', async () => {
      const result = await query(
        `SELECT EXISTS (
          SELECT FROM pg_indexes
          WHERE tablename = 'participants'
            AND indexdef LIKE '%sprint_id%fingerprint_hash%'
            AND indexdef LIKE '%UNIQUE%'
        )`
      );
      expect(result.rows[0].exists).toBe(true);
    });

    it('has pseudonym column (VARCHAR, NOT NULL)', async () => {
      const column = await getColumnInfo('participants', 'pseudonym');
      expect(column).toBeDefined();
      expect(column.data_type).toBe('character varying');
      expect(column.is_nullable).toBe('NO');
    });
  });

  describe('Topic Table', () => {
    
    it('table exists', async () => {
      const exists = await tableExists('topics');
      expect(exists).toBe(true);
    });

    it('has check constraint on body length (200-500 chars)', async () => {
      const result = await query(
        `SELECT EXISTS (
          SELECT FROM information_schema.check_constraints
          WHERE constraint_name LIKE '%body%length%'
            OR constraint_name LIKE '%valid_body%'
        )`
      );
      expect(result.rows[0].exists).toBe(true);
    });

    it('has foreign key to Sprint', async () => {
      const result = await query(
        `SELECT EXISTS (
          SELECT FROM information_schema.table_constraints tc
          JOIN information_schema.constraint_column_usage ccu
            ON tc.constraint_name = ccu.constraint_name
          WHERE tc.table_name = 'topics'
            AND tc.constraint_type = 'FOREIGN KEY'
            AND ccu.table_name = 'sprints'
        )`
      );
      expect(result.rows[0].exists).toBe(true);
    });

    it('has foreign key to Participant', async () => {
      const result = await query(
        `SELECT EXISTS (
          SELECT FROM information_schema.table_constraints tc
          JOIN information_schema.constraint_column_usage ccu
            ON tc.constraint_name = ccu.constraint_name
          WHERE tc.table_name = 'topics'
            AND tc.constraint_type = 'FOREIGN KEY'
            AND ccu.table_name = 'participants'
        )`
      );
      expect(result.rows[0].exists).toBe(true);
    });
  });

  describe('Support Allocation Table', () => {
    
    it('table exists', async () => {
      const exists = await tableExists('support_allocations');
      expect(exists).toBe(true);
    });

    it('has unique constraint on (participant_id, topic_id)', async () => {
      const result = await query(
        `SELECT EXISTS (
          SELECT FROM pg_indexes
          WHERE tablename = 'support_allocations'
            AND indexdef LIKE '%participant_id%topic_id%'
            AND indexdef LIKE '%UNIQUE%'
        )`
      );
      expect(result.rows[0].exists).toBe(true);
    });

    it('has support_count column with check constraint (1-2)', async () => {
      const column = await getColumnInfo('support_allocations', 'support_count');
      expect(column).toBeDefined();
      expect(column.data_type).toBe('integer');
      
      const constraintExists = await query(
        `SELECT EXISTS (
          SELECT FROM information_schema.check_constraints
          WHERE constraint_name LIKE '%support_count%'
        )`
      );
      expect(constraintExists.rows[0].exists).toBe(true);
    });
  });

  describe('Participant Note Table', () => {
    
    it('table exists', async () => {
      const exists = await tableExists('participant_notes');
      expect(exists).toBe(true);
    });

    it('has body column with max 300 chars', async () => {
      const column = await getColumnInfo('participant_notes', 'body');
      expect(column).toBeDefined();
      expect(column.character_maximum_length).toBe(300);
    });
  });

  describe('Creator Note Table', () => {
    
    it('table exists', async () => {
      const exists = await tableExists('creator_notes');
      expect(exists).toBe(true);
    });

    it('has body column with max 500 chars', async () => {
      const column = await getColumnInfo('creator_notes', 'body');
      expect(column).toBeDefined();
      expect(column.character_maximum_length).toBe(500);
    });
  });

  describe('Report Table', () => {
    
    it('table exists', async () => {
      const exists = await tableExists('reports');
      expect(exists).toBe(true);
    });

    it('has target_type column (enum or varchar)', async () => {
      const column = await getColumnInfo('reports', 'target_type');
      expect(column).toBeDefined();
      expect(['character varying', 'USER-DEFINED']).toContain(column.data_type);
    });
  });

  describe('Fingerprint Log Table', () => {
    
    it('table exists', async () => {
      const exists = await tableExists('fingerprint_logs');
      expect(exists).toBe(true);
    });

    it('has fingerprint_details column (JSON)', async () => {
      const column = await getColumnInfo('fingerprint_logs', 'fingerprint_details');
      expect(column).toBeDefined();
      expect(['json', 'jsonb']).toContain(column.data_type);
    });
  });

  describe('Indexes', () => {
    
    it('has index on sprints.starts_at', async () => {
      const result = await query(
        `SELECT EXISTS (
          SELECT FROM pg_indexes
          WHERE tablename = 'sprints'
            AND indexdef LIKE '%starts_at%'
        )`
      );
      expect(result.rows[0].exists).toBe(true);
    });

    it('has index on topics.sprint_id', async () => {
      const result = await query(
        `SELECT EXISTS (
          SELECT FROM pg_indexes
          WHERE tablename = 'topics'
            AND indexdef LIKE '%sprint_id%'
        )`
      );
      expect(result.rows[0].exists).toBe(true);
    });

    it('has index on participants.sprint_id', async () => {
      const result = await query(
        `SELECT EXISTS (
          SELECT FROM pg_indexes
          WHERE tablename = 'participants'
            AND indexdef LIKE '%sprint_id%'
        )`
      );
      expect(result.rows[0].exists).toBe(true);
    });
  });
});
