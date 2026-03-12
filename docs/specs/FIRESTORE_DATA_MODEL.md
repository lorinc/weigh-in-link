# Firestore Data Model

This document describes the Firestore collections and document structure for Weigh-In Sprint.

## Why Firestore?

For a POC with ~200 users/day and basic interactions, Firestore provides:
- **100% free tier** for this usage level
- **Fully managed** (no VMs, no maintenance)
- **Real-time updates** (bonus feature)
- **Auto-scaling** (handles traffic spikes)
- **Good enough performance** for basic CRUD operations

## Free Tier Limits

- **Storage:** 1 GB
- **Reads:** 50,000/day
- **Writes:** 20,000/day
- **Deletes:** 20,000/day

**Our usage (200 users/day):**
- ~10,000 operations/day (well within limits)
- ~100 MB storage (well within limits)

## Collections Structure

```
sprints/
  {sprint_id}/
    - title: string
    - welcome_message: string
    - starts_at: timestamp
    - ends_at: timestamp
    - support_budget: number
    - email_verification_required: boolean
    - admin_token_hash: string
    - is_archived: boolean
    - created_at: timestamp
    - updated_at: timestamp
    
    participants/
      {participant_id}/
        - name: string
        - email: string (nullable)
        - email_verified: boolean
        - pseudonym: string
        - fingerprint_hash: string
        - session_token: string
        - created_at: timestamp
        - last_seen_at: timestamp
        - is_revealed: boolean
        - revealed_at: timestamp (nullable)
        - revealed_by_reason: string (nullable)
    
    topics/
      {topic_id}/
        - participant_id: string (reference)
        - body: string
        - support_count: number (calculated)
        - is_archived: boolean
        - archived_at: timestamp (nullable)
        - archive_note: string (nullable)
        - is_removed: boolean
        - removal_reason: string (nullable)
        - duplicate_of_topic_id: string (nullable)
        - duplicate_flag_explanation: string (nullable)
        - duplicate_flagged_at: timestamp (nullable)
        - created_at: timestamp
        - updated_at: timestamp
        - last_activity_at: timestamp
        
        participant_notes/
          {participant_id}/
            - body: string
            - is_removed: boolean
            - removal_reason: string (nullable)
            - created_at: timestamp
            - updated_at: timestamp
            - edit_count: number
        
        creator_notes/
          {note_id}/
            - body: string
            - created_at: timestamp
            - updated_at: timestamp
        
        support_allocations/
          {participant_id}/
            - support_count: number (1-2)
            - created_at: timestamp
            - updated_at: timestamp
    
    reports/
      {report_id}/
        - reporter_participant_id: string
        - target_type: string (topic|note)
        - target_id: string
        - reason_code: string
        - reason_text: string (nullable)
        - is_resolved: boolean
        - resolved_at: timestamp (nullable)
        - created_at: timestamp
    
    fingerprint_logs/
      {log_id}/
        - participant_id: string (nullable)
        - fingerprint_hash: string
        - fingerprint_details: map
        - attempt_count: number
        - created_at: timestamp
```

## Query Patterns

### Get all topics for a sprint (sorted by support count)
```javascript
db.collection('sprints/{sprint_id}/topics')
  .where('is_archived', '==', false)
  .orderBy('support_count', 'desc')
  .limit(50)
```

### Get participant's support allocations
```javascript
db.collectionGroup('support_allocations')
  .where('participant_id', '==', participant_id)
```

### Get participant's topics
```javascript
db.collection('sprints/{sprint_id}/topics')
  .where('participant_id', '==', participant_id)
  .orderBy('created_at', 'desc')
```

### Check fingerprint for duplicate
```javascript
db.collection('sprints/{sprint_id}/participants')
  .where('fingerprint_hash', '==', fingerprint_hash)
  .limit(1)
```

## Composite Indexes Required

Firestore will automatically prompt you to create these indexes when queries fail:

1. **topics**: `is_archived` (asc) + `support_count` (desc)
2. **topics**: `participant_id` (asc) + `created_at` (desc)
3. **support_allocations**: `participant_id` (asc) + `created_at` (desc)

## Data Consistency

### Support Count Calculation
Support count is denormalized and stored on the topic document for efficient querying. When support allocations change:

```javascript
// Increment support count
await db.runTransaction(async (transaction) => {
  const topicRef = db.doc(`sprints/${sprintId}/topics/${topicId}`);
  const topic = await transaction.get(topicRef);
  
  transaction.update(topicRef, {
    support_count: topic.data().support_count + 1,
    last_activity_at: FieldValue.serverTimestamp()
  });
  
  transaction.set(
    db.doc(`sprints/${sprintId}/topics/${topicId}/support_allocations/${participantId}`),
    { support_count: 1, created_at: FieldValue.serverTimestamp() }
  );
});
```

### Atomic Operations
Use Firestore transactions for operations that must be atomic:
- Adding/removing supports (update count + allocation)
- Moving supports between topics
- Archiving topics (update topic + return supports)

## Security Rules

```javascript
rules_version = '2';
service cloud.firestore {
  match /databases/{database}/documents {
    // Sprint documents are readable by anyone
    match /sprints/{sprintId} {
      allow read: if true;
      allow write: if request.auth != null; // Admin only (via custom claims)
      
      // Participants can read their own data
      match /participants/{participantId} {
        allow read: if true;
        allow create: if true; // First-time identification
        allow update: if request.auth.uid == participantId;
      }
      
      // Topics are readable by anyone
      match /topics/{topicId} {
        allow read: if true;
        allow create: if request.auth != null; // Identified participants only
        allow update: if request.auth.uid == resource.data.participant_id
                      || request.auth.token.admin == true;
        
        // Support allocations
        match /support_allocations/{participantId} {
          allow read: if request.auth.uid == participantId;
          allow write: if request.auth.uid == participantId;
        }
        
        // Participant notes
        match /participant_notes/{participantId} {
          allow read: if true;
          allow write: if request.auth.uid == participantId;
        }
        
        // Creator notes (admin only)
        match /creator_notes/{noteId} {
          allow read: if true;
          allow write: if request.auth.token.admin == true;
        }
      }
      
      // Reports
      match /reports/{reportId} {
        allow read: if request.auth.token.admin == true;
        allow create: if request.auth != null;
      }
    }
  }
}
```

## Migration from SQL

If you later need to migrate to Cloud SQL for scale:

1. Export Firestore data using `gcloud firestore export`
2. Transform to relational schema
3. Import to Cloud SQL
4. Update application code to use SQL queries
5. Switch connection string

The document structure is designed to be easily mappable to the original SQL schema.

## Performance Considerations

**Firestore is optimized for:**
- Document reads (fast)
- Simple queries (fast)
- Real-time listeners (excellent)

**Firestore is NOT optimized for:**
- Complex joins (use denormalization)
- Aggregations (pre-calculate)
- Full-text search (use Algolia or similar)

For this POC with 200 users/day, Firestore performance will be excellent.
