# Data Model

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

## Relationships

### Sprint → Participants
- One-to-many relationship
- Participants are scoped to a single sprint
- Each participant has a unique pseudonym within the sprint

### Sprint → Topics
- One-to-many relationship
- Topics are scoped to a single sprint
- Each topic is created by one participant

### Topic → Support Allocations
- One-to-many relationship
- Each participant can allocate 1-2 supports per topic
- Support count is denormalized on topic for performance

### Topic → Participant Notes
- One-to-many relationship
- Each participant can add one note per topic
- Notes are identified by participant_id as document ID

### Topic → Creator Notes
- One-to-many relationship (though typically one note per topic)
- Creator can add notes to any topic
- Displayed differently from participant notes

### Participant → Fingerprint Logs
- One-to-many relationship
- Tracks all fingerprint attempts for duplicate detection
- Links fingerprints to participants

## Indexes

### Composite Indexes Required

Firestore requires these composite indexes for efficient queries:

1. **topics**: `is_archived` (asc) + `support_count` (desc)
2. **topics**: `participant_id` (asc) + `created_at` (desc)
3. **support_allocations**: `participant_id` (asc) + `created_at` (desc)

## Data Consistency

### Support Count Calculation
Support count is denormalized and stored on the topic document for efficient querying. When support allocations change, the count is updated atomically using Firestore transactions.

### Atomic Operations
Use Firestore transactions for operations that must be atomic:
- Adding/removing supports (update count + allocation)
- Moving supports between topics
- Archiving topics (update topic + return supports)

## Security Rules

Firestore security rules enforce:
- Sprint documents are readable by anyone
- Participants can only read/write their own data
- Topics are readable by anyone, writable by creator or admin
- Support allocations are private to each participant
- Creator notes require admin authentication
- Reports are only visible to admins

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

## Free Tier Limits

- **Storage:** 1 GB
- **Reads:** 50,000/day
- **Writes:** 20,000/day
- **Deletes:** 20,000/day

**Our usage (200 users/day):**
- ~10,000 operations/day (well within limits)
- ~100 MB storage (well within limits)
