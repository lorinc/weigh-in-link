# Weigh-In Sprint — Functional Specification

## 1. Purpose

Weigh-In Sprint is a simple, time-boxed feedback collection tool that allows one person to create a campaign, gather prioritized feedback from a closed group, and view consolidated results.

It is not a permanent forum or formal voting system. It is a lightweight signal-gathering tool optimized for:
- **Fast setup** — Create a sprint in minutes
- **Easy participation** — Browse first, identify on first action
- **Clear prioritization** — Limited supports force meaningful choices
- **Consolidated feedback** — Topics, supports, and contextual notes in one view

## 2. Product Principles

1. **One-person setup.** Anyone can create a sprint without creating an account.
2. **Browse first.** Participants can read everything before identifying themselves.
3. **First-action identification.** Identity is requested only when a participant first tries to act.
4. **Time-boxed.** Every sprint has a defined start and end date.
5. **Anonymous participation.** Random pseudonyms protect identity while allowing conversation.
6. **Low-friction prioritization.** Participants have a small number of movable supports.
7. **Focused signal.** Short topics with optional contextual notes, not threaded discussions.
8. **Rough signal, not perfect enforcement.** Useful directional feedback, not enterprise-grade identity assurance.

## 3. MVP Scope

### Included
- Create a weigh-in sprint (no account required)
- Magic admin link for sprint creator
- Configurable sprint timeframe
- Welcome message and sprint title
- Public shareable sprint link
- Optional email verification for participants
- Browser fingerprinting for one-identity-per-device
- Random pseudonym assignment
- Topic browsing
- Short topic creation (200-500 characters)
- Duplicate topic detection and suggestions
- Configurable support budget (1-10, default 5)
- Max 2 supports per topic per participant
- Movable supports
- One editable participant note per topic
- Topic and note reporting
- Conduct code enforcement with identity reveal
- Creator ability to add notes to topics
- Creator ability to archive topics (returns supports)
- Automatic sprint closure and read-only state
- Character count indicator with helpful labels
- Contextual help tooltips and manual links
- Topic owner self-flagging as possible duplicate

### Excluded
- Persistent creator accounts
- Participant accounts (session-based only)
- Threaded comments or replies
- Comment voting
- Email notifications
- Topic status workflows
- Analytics beyond basic ranking and counts
- File attachments
- Private messaging
- Topic editing by participants after creation
- Support weighting by participant characteristics

## 4. Core Concepts

### 4.1 Weigh-In Sprint
A weigh-in sprint is a temporary feedback board created for a specific time window.

Each sprint contains:
- **Title** — Short name for the sprint
- **Welcome message** — Brief intro text explaining the purpose
- **Start date/time** — When participation opens
- **End date/time** — When the sprint closes
- **Shareable URL** — Public link for participants
- **Admin URL** — Magic link for creator (with admin token)
- **Support budget** — Number of supports per participant (1-10, default 5)
- **Email verification setting** — Whether participants must verify email
- **Topics** — Issues/suggestions submitted by participants
- **Participant notes** — Contextual additions to topics
- **Support allocations** — How participants have distributed their supports

### 4.2 Topic
A topic is a short issue, suggestion, or concern submitted by a participant.

Each topic contains:
- **Body text** — 200-500 characters
- **Creator pseudonym** — Random animal name
- **Support count** — Total active supports
- **Participant notes** — Additional context from participants
- **Creator notes** — Notes added by sprint creator
- **Created timestamp**
- **Last activity timestamp**
- **Archive state** — Whether archived by creator
- **Removal state** — Whether removed for conduct violations

### 4.3 Participant Note
A participant note is one editable piece of additional information attached by a participant to a topic.

Notes exist to add:
- Examples
- Clarifications
- Extra detail
- Local context

Notes are not threaded comments or discussions.

### 4.4 Pseudonym System
Each participant receives a randomly generated pseudonym (e.g., "Green Porcupine", "Highland Manta").

Pseudonyms:
- Are assigned on first identification
- Remain consistent throughout the sprint
- Are visible on topics and notes created by that participant
- Protect real identity unless conduct code is violated
- Are unique within each sprint

## 5. Roles

### 5.1 Visitor
A visitor is anyone viewing the sprint without having identified themselves.

A visitor can:
- Open the sprint link
- Read the welcome message
- Browse topics
- View support counts
- Read participant notes
- See whether the sprint is open or closed
- See time remaining until close

A visitor cannot:
- Create topics
- Add supports
- Add notes
- Report content
- See their own support allocation

### 5.2 Participant
A participant is someone who has identified themselves to take part in the sprint.

A participant can:
- Create topics (200-500 characters)
- Add and remove supports
- Move supports between topics
- Add one note per topic
- Edit their own note while the sprint is open
- Report topics and notes
- View where their supports are currently placed
- See their assigned pseudonym

A participant cannot:
- Edit topics after creation
- Reply to notes
- See other participants' real identities
- See who placed supports on which topics
- Access admin functions

### 5.3 Sprint Creator
The sprint creator is the person who created the sprint and holds the admin link.

The creator can:
- Edit sprint details before start date
- View all topics and notes
- Add one note per topic (visible as "Sprint Creator")
- Archive topics (returns supports to participants)
- Remove topics and notes for conduct violations
- Reveal participant identity when conduct code is violated
- View reports
- Close the sprint early if needed
- View final results after closure

The creator cannot:
- See participant identities unless conduct code is violated
- Edit participant-created content
- Manipulate support counts
- Participate as a regular participant (separate role)

## 6. Sprint Setup

### 6.1 Sprint Creation Flow
Anyone can create a sprint by visiting the platform and entering:
1. **Sprint title** (required, max 100 characters)
2. **Welcome message** (required, max 500 characters)
3. **Start date/time** (required, must be future or now)
4. **End date/time** (required, must be after start)
5. **Support budget** (optional, 1-10, default 5)
6. **Email verification** (optional, checkbox, default off)

### 6.2 Sprint Creation Output
After creation, the creator receives:
- **Shareable sprint URL** — For participants
- **Admin URL** — Magic link with admin token for creator access
- **Confirmation screen** — Shows both URLs with copy buttons

The admin URL format: `https://weighin.link/sprint/{sprint_id}/admin/{admin_token}`

The participant URL format: `https://weighin.link/sprint/{sprint_id}`

### 6.3 Admin Link Security
The admin token:
- Is a cryptographically secure random string
- Is the only authentication mechanism for the creator
- Should be treated as a password
- Cannot be regenerated (if lost, creator loses admin access)
- Is not stored in plain text (hashed in database)

### 6.4 Sprint Editing
Before the start date, the creator can edit:
- Sprint title
- Welcome message
- Start date/time (cannot move to past)
- End date/time (must remain after start)
- Support budget (does not affect existing participants)
- Email verification setting (does not affect existing participants)

After the start date, all settings are locked.

## 7. Participant Identification

### 7.1 First-Action Trigger
A visitor is prompted for identification only when attempting to:
- Create a topic
- Add support to a topic
- Add a note to a topic
- Report a topic or note

### 7.2 Identification Inputs

**Default mode (name only):**
- Name (required, max 50 characters)

**Email verification mode:**
- Name (required, max 50 characters)
- Email (required, valid format)
- Verification code sent to email

### 7.3 Browser Fingerprinting
On first identification, the system captures:
- User agent
- Screen resolution
- Timezone
- Installed fonts (hash)
- Canvas fingerprint
- WebGL fingerprint

This fingerprint is used to:
- Detect multiple identity attempts from same device
- Prevent one person from creating multiple participant sessions
- Link conduct violations to devices

### 7.4 Pseudonym Assignment
On successful identification, the system:
1. Generates a random pseudonym (adjective + animal)
2. Ensures uniqueness within the sprint
3. Displays the pseudonym to the participant
4. Uses the pseudonym on all participant-created content

Example pseudonyms:
- Green Porcupine
- Highland Manta
- Crimson Falcon
- Azure Elephant
- Golden Sparrow

### 7.5 Session Persistence
After identification:
- Session is stored in browser (cookie/localStorage)
- Session remains active for sprint duration
- Session includes participant ID and pseudonym
- Clearing browser data requires re-identification
- Re-identification from same fingerprint restores same pseudonym

### 7.6 Email Verification Flow
When email verification is enabled:
1. Participant enters name and email
2. System sends 6-digit verification code
3. Participant enters code within 15 minutes
4. On success, session is created and pseudonym assigned
5. Email is stored but not displayed publicly

### 7.7 Anti-Gaming Controls
To reduce abuse without heavy authentication:
- One fingerprint = one participant per sprint
- Rate limits on topic creation (3 per 24 hours)
- Rate limits on note creation (10 per 24 hours)
- Rate limits on support moves (20 per 24 hours)
- Duplicate fingerprint attempts logged for review

## 8. Support Model

### 8.1 Support Budget
Each participant receives a configurable number of supports (1-10, default 5).

The support budget:
- Is set by the sprint creator at creation
- Applies to all participants in that sprint
- Cannot be changed after sprint starts
- Is fully allocated or partially allocated at participant's discretion

### 8.2 Per-Topic Cap
A participant may place at most 2 supports on the same topic.

This cap:
- Is fixed (not configurable)
- Prevents one topic from monopolizing one participant's budget
- Encourages distribution across multiple topics

### 8.3 Support Actions
While the sprint is open, a participant may:
- **Add support** — Place 1 or 2 supports on a topic
- **Remove support** — Take back supports from a topic
- **Move support** — Remove from one topic and add to another
- **View allocation** — See where all their supports are currently placed

### 8.4 Support Visibility
Each topic displays:
- **Total support count** — Sum of all supports from all participants

Not visible:
- Which participants placed supports
- How many supports each participant placed
- Support allocation history

### 8.5 Archived Topics and Supports
When a creator archives a topic:
- All active supports on that topic are removed
- Supports are immediately returned to participants
- Topic remains visible with archive label
- Historical support count is preserved and displayed
- Topic becomes read-only

### 8.6 Closed Sprint Behavior
When the sprint closes:
- Support placement is frozen
- No further support changes allowed
- Final ranking becomes fixed
- Participants can still view their allocation

## 9. Topic Creation and Rules

### 9.1 Topic Format
A topic is a single text field with character constraints.

**Length requirements:**
- Minimum: 200 characters
- Maximum: 500 characters
- Character counter displayed in real-time

**Character counter labels:**
- 0-199: "Write more please" (red, cannot submit)
- 200-299: "Short, but okay" (yellow, can submit)
- 300-400: "Perfect" (green)
- 401-475: "Bit wordy" (yellow)
- 476-500: "Too much" (orange)
- 500+: "Cannot write more" (red, input blocked)

### 9.2 Topic Creation Flow
When a participant creates a topic:
1. Click "Create Topic" button
2. Enter topic text in textarea with live character counter
3. System checks for similar existing topics
4. If similar topics found, show suggestions with option to:
   - Support an existing topic instead
   - Continue creating new topic
5. Confirm and publish
6. Topic appears immediately on board

### 9.3 Duplicate Detection
Before publishing a new topic, the system:
- Analyzes topic text for semantic similarity
- Searches existing topics using keyword matching and embeddings
- Shows top 3-5 similar topics if found
- Displays similarity score or explanation
- Allows participant to choose existing topic or proceed

This is advisory, not mandatory. Participants can always proceed with creation.

### 9.4 Topic Metadata
Each topic stores:
- Body text
- Creator participant ID (for fingerprint tracking)
- Creator pseudonym (for display)
- Created timestamp
- Last activity timestamp (updated on new note or support)
- Support count (calculated from support allocations)
- Archive state (boolean)
- Archived at timestamp
- Archived by creator note
- Removal state (boolean)
- Removal reason

### 9.5 Topic Editing
Topics cannot be edited after creation by anyone.

Clarification and amendment should happen through participant notes.

### 9.6 Topic Rate Limits
Per participant:
- Maximum 3 new topics per 24 hours
- Minimum 30 seconds between topic creations
- Block empty or whitespace-only topics

### 9.7 Topic Self-Flagging as Duplicate
Topic creators can flag their own topics as possible duplicates or overlaps with other topics.

**Purpose:**
- Allow topic creators to acknowledge similarity after creation
- Help participants and creators understand topic relationships
- Reduce fragmentation without requiring moderator intervention
- Preserve both topics while signaling overlap

**Flagging Mechanism:**
A topic creator can:
- Flag their topic as "possibly duplicate/overlaps with" another topic
- Select one target topic to link to
- Add optional brief explanation (max 100 characters)
- Unflag or change the linked topic while sprint is open

**Flagging Restrictions:**
- Only the topic creator can flag their own topic
- Can only flag one topic at a time (one-to-one relationship)
- Cannot flag archived or removed topics
- Cannot create circular references (A→B, B→A blocked)
- Sprint creator cannot flag on behalf of participants

**Display Behavior:**
When a topic is flagged as duplicate:
- Shows badge/label: "Possible duplicate" or "May overlap with"
- Displays link to the related topic
- Shows creator's optional explanation if provided
- Both topics remain fully functional (can receive supports, notes)
- Flagged topic is NOT deprioritized in ranking
- Visual indicator is subtle, not alarming

**Participant Experience:**
When viewing a flagged topic:
- See the duplicate flag clearly but non-intrusively
- Click link to view related topic
- Can still support either or both topics
- Can add notes to clarify differences

**Sprint Creator View:**
Sprint creators can:
- See all self-flagged duplicate relationships
- Use this information to decide on archival
- Add creator notes to acknowledge the overlap
- Archive one or both topics if appropriate

**Use Cases:**
1. Creator realizes after posting their topic is similar to existing one
2. Creator wants to acknowledge overlap but believes both perspectives are valid
3. Creator wants to help participants find related discussions
4. Creator made duplicate by mistake but topic already has supports/notes

**Not Included:**
- Automatic merging of flagged topics
- Voting on whether topics are duplicates
- Moderator-initiated flagging (only self-flagging)
- Support consolidation or transfer
- Hiding or deprioritizing flagged topics

## 10. Participant Notes

### 10.1 Note Purpose
Participant notes exist for:
- Providing examples
- Adding clarification
- Sharing extra detail
- Offering local context

They are not threaded comments or discussions.

### 10.2 One Note Per Participant Per Topic
Each participant may attach one note to each topic.

If a participant adds a note:
- They can edit it while the sprint is open
- They cannot delete it (only edit to blank)
- It displays their pseudonym
- It appears in the topic's note list

### 10.3 Note Length
Recommended maximum: 300 characters

Character counter with labels:
- 0-300: Character count shown
- 300+: "Cannot write more" (input blocked)

### 10.4 Note Display
Notes appear under the topic in a list:
- Sorted by creation time (newest first) or support count of note author
- Show pseudonym of note author
- Show timestamp
- Show "edited" indicator if modified
- Collapsed by default if many notes (e.g., "Show 12 more notes")

### 10.5 Note Editing
A participant can edit their own note:
- While the sprint is open
- Unlimited times
- Edit indicator appears after first edit
- No edit history visible to others

### 10.6 Creator Notes
The sprint creator can add one note per topic:
- Displayed as "Sprint Creator" (not a pseudonym)
- Visually distinct (different background color or icon)
- Can be added during or after the sprint
- Can be edited anytime by creator
- Useful for acknowledging, clarifying, or responding

## 11. Moderation and Conduct Enforcement

### 11.1 Conduct Code
The platform enforces a baseline conduct code prohibiting:
- Personal attacks or harassment
- Doxxing or sharing personal contact information
- Naming individuals in harmful contexts
- Threats or abusive language
- Spam or irrelevant content
- Impersonation attempts

### 11.2 Reporting System
Any identified participant can report:
- A topic
- A participant note

Report reasons:
- Harassment or abuse
- Personal information shared
- Accusation against named person
- Off-topic or spam
- Duplicate
- Other (with free text)

### 11.3 Report Handling
When a report is submitted:
- Creator sees it in admin panel
- Report includes reporter pseudonym, target content, reason, timestamp
- Creator can review and take action

### 11.4 Creator Actions
The creator can:
- **Remove topic** — Topic shows tombstone "Removed for conduct violation"
- **Remove note** — Note shows tombstone "Removed for conduct violation"
- **Reveal identity** — If conduct code violated, creator can see:
  - Participant's real name
  - Email (if verified)
  - Browser fingerprint details
  - All content created by that participant

### 11.5 Removal Tombstones
Removed content leaves a visible tombstone:
- "This topic was removed for violating the conduct code"
- "This note was removed for violating the conduct code"
- Supports on removed topics are returned to participants
- Tombstone remains visible for transparency

### 11.6 Identity Reveal Process
When creator reveals a participant's identity:
1. Creator clicks "Reveal Identity" on a report or content item
2. System shows confirmation warning
3. On confirm, creator sees:
   - Real name
   - Email (if provided)
   - Fingerprint summary
   - List of all topics and notes by this participant
4. Action is logged internally
5. Participant is not notified

## 12. Sprint Lifecycle

### 12.1 Sprint States
A sprint can be in one of four states:

**Scheduled:**
- Created but start date is in the future
- Creator can edit settings
- Participants can view but not interact
- Shows countdown to start

**Active:**
- Current time is between start and end dates
- Participants can create topics, add supports, add notes
- Creator can moderate and add notes
- Settings are locked

**Closed:**
- End date has passed
- All participant actions disabled
- Board becomes read-only
- Creator can still add notes and archive topics
- Final ranking is visible

**Archived:**
- Creator has archived the sprint (optional)
- Entire sprint is read-only
- Preserved for historical reference

### 12.2 Automatic Closure
At the configured end date/time:
- Sprint automatically transitions to closed state
- All participant actions are disabled
- Support allocations are frozen
- Topics and notes become read-only
- Board remains visible

### 12.3 Creator Actions After Closure
After a sprint closes, the creator can:
- View final ranked topics
- Add or edit creator notes on topics
- Archive individual topics (returns supports, adds tombstone)
- Export results (future feature)
- Archive entire sprint

### 12.4 Topic Archival
The creator can archive individual topics:
- During active sprint (rare, for duplicates or violations)
- After sprint closes (for organization)

When a topic is archived:
- Supports are returned to participants
- Topic shows "Archived" label
- Historical support count is preserved
- Topic remains readable
- Topic moves to bottom of list
- Creator can add an archive note explaining why

## 13. Sorting, Discovery, and Display

### 13.1 Default Topic Order
**During active sprint:**
1. Active topics sorted by support count (descending)
2. Ties broken by most recent activity timestamp
3. Archived topics at the end

**After sprint closes:**
1. Topics sorted by final support count (descending)
2. Ties broken by most recent activity timestamp
3. Archived topics at the end

### 13.2 Topic List Display
Each topic in the list shows:
- Topic text (truncated if long, click to expand)
- Support count (prominent)
- Number of notes
- Creator pseudonym
- Time since creation or last activity
- Archive label (if archived)

### 13.3 Search
MVP should support simple keyword search:
- Search over topic text only
- Case-insensitive
- Highlight matching terms
- Filter topic list to matches

### 13.4 Filters
Basic filtering options:
- All topics
- Active topics only
- Archived topics only
- My topics (topics I created)
- Topics I supported

### 13.5 Participant Dashboard
Identified participants see a dashboard showing:
- Supports remaining: X of Y
- Topics I've supported (with support count per topic)
- Topics I've created
- Notes I've added

## 14. User Experience Requirements

### 14.1 Sprint Home Screen
The sprint home screen displays:
- Sprint title (large, prominent)
- Welcome message
- Sprint state indicator (Scheduled/Active/Closed)
- Time remaining (if active) or "Closed" label
- Topic list
- Create Topic button (if active and identified)
- Search and filter controls

### 14.2 Mobile-First Design
All core flows must work cleanly on mobile:
- Responsive layout
- Touch-friendly buttons (min 44px)
- Readable text without zooming
- Minimal scrolling for key actions
- Fast load times

### 14.3 Action Simplicity
Every core action should be 1-2 steps:
- **Support a topic:** Click support button → confirm
- **Create topic:** Click create → enter text → publish
- **Add note:** Click add note → enter text → save
- **Move support:** Click remove → click add on different topic

### 14.4 Visual Feedback
The system should provide clear feedback:
- Support count updates immediately
- "Supports remaining" updates in real-time
- Success messages for actions
- Error messages for validation failures
- Loading states for async operations

### 14.5 Accessibility
Minimum accessibility requirements:
- Semantic HTML
- ARIA labels where needed
- Keyboard navigation support
- Color contrast meeting WCAG AA
- Screen reader friendly

### 14.6 Contextual Help System
The platform provides contextual help through (?) icons placed strategically throughout the interface.

**Help Icon Behavior:**
- **Mouseover:** Shows brief tooltip (1-2 sentences) explaining the feature
- **Click:** Opens detailed manual in new tab/modal, scrolled to relevant section
- **Visual style:** Small (?) icon, subtle but discoverable, consistent placement

**Help Icon Locations:**

1. **Support Button** (next to or on button)
   - Tooltip: "Use your supports to prioritize topics. You have X supports total, max 2 per topic."
   - Links to: Manual section on Support Model

2. **Create Topic Button**
   - Tooltip: "Create a new topic (200-500 characters). We'll suggest similar topics to reduce duplicates."
   - Links to: Manual section on Topic Creation

3. **Topic Character Counter** (bottom right of input)
   - Tooltip: "Topics must be 200-500 characters. Aim for 'Perfect' range for best clarity."
   - Links to: Manual section on Topic Format

4. **Add Note Input** (bottom right of note textarea)
   - Tooltip: "Add context or examples (max 300 characters). You can edit this anytime while the sprint is open."
   - Links to: Manual section on Participant Notes

5. **Pseudonym Display** (next to "You are Green Porcupine")
   - Tooltip: "Your random pseudonym keeps you anonymous. Only revealed to creator if conduct code is violated."
   - Links to: Manual section on Pseudonym System

6. **Support Budget Display** ("X of Y supports remaining")
   - Tooltip: "Move supports freely between topics. Supports are returned when topics are archived."
   - Links to: Manual section on Support Actions

7. **Report Button**
   - Tooltip: "Report content that violates the conduct code. Creator will review your report."
   - Links to: Manual section on Reporting System

8. **Sprint Timer** (countdown display)
   - Tooltip: "Sprint closes automatically at end time. All actions will be disabled but content remains visible."
   - Links to: Manual section on Sprint Lifecycle

9. **Email Verification Prompt** (if enabled)
   - Tooltip: "Email verification helps prevent duplicate participation. Your email is never shown publicly."
   - Links to: Manual section on Email Verification

10. **Archive Topic Button** (creator only)
    - Tooltip: "Archiving returns supports to participants and marks topic as resolved. Topic remains readable."
    - Links to: Manual section on Topic Archival

11. **Flag as Duplicate Button** (topic owner only)
    - Tooltip: "Flag your topic as possibly overlapping with another. Both topics remain active and rankable."
    - Links to: Manual section on Topic Self-Flagging

**Manual Structure:**
The detailed manual should be a single-page document with:
- Anchor links for each section
- Clear headings matching help topics
- Screenshots or diagrams where helpful
- Concise explanations (not the full spec)
- Searchable/indexable content

**Implementation Notes:**
- Help icons should not clutter the interface
- On mobile, tap to show tooltip, tap again to open manual
- Tooltips should auto-dismiss after 5 seconds or on click outside
- Manual can be generated from this spec or written separately for end-users
- Track which help topics are most accessed to improve UX

## 15. Data Model Summary

### Sprint
- id (UUID)
- title (string, max 100)
- welcome_message (string, max 500)
- starts_at (timestamp)
- ends_at (timestamp)
- support_budget (integer, 1-10, default 5)
- email_verification_required (boolean, default false)
- admin_token_hash (string)
- public_url (string)
- admin_url (string)
- is_archived (boolean, default false)
- created_at (timestamp)
- updated_at (timestamp)

### Participant
- id (UUID)
- sprint_id (foreign key)
- name (string, max 50)
- email (string, nullable)
- email_verified (boolean, default false)
- pseudonym (string)
- fingerprint_hash (string)
- session_token (string)
- created_at (timestamp)
- last_seen_at (timestamp)
- is_revealed (boolean, default false)
- revealed_at (timestamp, nullable)
- revealed_by_reason (string, nullable)

### Topic
- id (UUID)
- sprint_id (foreign key)
- participant_id (foreign key)
- body (string, 200-500 chars)
- support_count (integer, calculated)
- is_archived (boolean, default false)
- archived_at (timestamp, nullable)
- archive_note (string, nullable)
- is_removed (boolean, default false)
- removal_reason (string, nullable)
- duplicate_of_topic_id (foreign key, nullable)
- duplicate_flag_explanation (string, max 100, nullable)
- duplicate_flagged_at (timestamp, nullable)
- created_at (timestamp)
- updated_at (timestamp)
- last_activity_at (timestamp)

### ParticipantNote
- id (UUID)
- sprint_id (foreign key)
- topic_id (foreign key)
- participant_id (foreign key)
- body (string, max 300)
- is_removed (boolean, default false)
- removal_reason (string, nullable)
- created_at (timestamp)
- updated_at (timestamp)
- edit_count (integer, default 0)

### CreatorNote
- id (UUID)
- sprint_id (foreign key)
- topic_id (foreign key)
- body (string, max 500)
- created_at (timestamp)
- updated_at (timestamp)

### SupportAllocation
- id (UUID)
- sprint_id (foreign key)
- topic_id (foreign key)
- participant_id (foreign key)
- support_count (integer, 1-2)
- created_at (timestamp)
- updated_at (timestamp)

### Report
- id (UUID)
- sprint_id (foreign key)
- reporter_participant_id (foreign key)
- target_type (enum: topic, note)
- target_id (UUID)
- reason_code (enum)
- reason_text (string, nullable)
- is_resolved (boolean, default false)
- resolved_at (timestamp, nullable)
- created_at (timestamp)

### FingerprintLog
- id (UUID)
- sprint_id (foreign key)
- participant_id (foreign key, nullable)
- fingerprint_hash (string)
- fingerprint_details (JSON)
- attempt_count (integer)
- created_at (timestamp)

## 16. Validation Rules

### Sprint Rules
- Title required, 1-100 characters
- Welcome message required, 1-500 characters
- Start date must be present or future
- End date must be after start date
- Support budget must be 1-10
- Admin token must be cryptographically secure

### Participant Rules
- Name required, 1-50 characters
- Email required if email verification enabled
- Email must be valid format
- One participant per fingerprint per sprint
- Pseudonym must be unique within sprint

### Topic Rules
- Body required, 200-500 characters
- Cannot create if sprint not active
- Rate limit: 3 per participant per 24 hours
- Minimum 30 seconds between creations

### Duplicate Flagging Rules
- Only topic creator can flag their own topic
- Can only flag one topic at a time (one-to-one)
- Cannot flag archived or removed topics
- Cannot create circular references (A→B and B→A)
- Explanation max 100 characters (optional)
- Can unflag or change target while sprint is open

### Note Rules
- Body max 300 characters
- One note per participant per topic
- Cannot add if sprint closed
- Can only edit own notes

### Support Rules
- Total supports cannot exceed sprint budget
- Max 2 supports per topic per participant
- Cannot modify supports if sprint closed
- Archived topics cannot receive supports

## 17. Key User Flows

### 17.1 Create Sprint
1. Visitor lands on platform home
2. Clicks "Create Weigh-In Sprint"
3. Fills form: title, welcome message, dates, settings
4. Clicks "Create Sprint"
5. Receives shareable URL and admin URL
6. Copies URLs to share

### 17.2 Browse Sprint as Visitor
1. Visitor opens shareable sprint URL
2. Sees sprint title, welcome message, state
3. Browses topic list sorted by support count
4. Clicks topic to see details and notes
5. Sees "Create Topic" or "Support" prompts to identify

### 17.3 First Participation
1. Visitor clicks "Support" on a topic
2. Modal appears: "Identify to participate"
3. Enters name (and email if required)
4. Receives pseudonym: "You are Green Porcupine"
5. Support is applied immediately
6. Dashboard shows supports remaining

### 17.4 Create Topic
1. Identified participant clicks "Create Topic"
2. Enters topic text (200-500 chars) with live counter
3. System suggests similar topics
4. Participant reviews suggestions
5. Chooses to support existing or continue
6. Topic published and appears in list

### 17.5 Add Note to Topic
1. Participant opens topic detail
2. Clicks "Add Note"
3. Enters note text (max 300 chars)
4. Clicks "Save"
5. Note appears under topic with pseudonym

### 17.6 Move Supports
1. Participant views dashboard
2. Sees current support allocation
3. Clicks "Remove" on Topic A (1 support)
4. Support returns to available pool
5. Navigates to Topic B
6. Clicks "Support" to add 1 support
7. Dashboard updates

### 17.7 Report Content
1. Participant sees inappropriate topic/note
2. Clicks "Report" button
3. Selects reason from dropdown
4. Optionally adds explanation
5. Submits report
6. Confirmation message shown

### 17.8 Creator Reviews Reports
1. Creator opens admin URL
2. Navigates to "Reports" tab
3. Sees list of reports with details
4. Clicks on report to review
5. Reads reported content and reason
6. Decides action: remove content or reveal identity
7. Takes action and marks report resolved

### 17.9 Creator Archives Topic
1. Creator opens admin URL
2. Navigates to topic list
3. Clicks "Archive" on a topic
4. Optionally adds archive note
5. Confirms action
6. Topic moves to archived section
7. Supports returned to participants

### 17.10 Sprint Closes
1. End date/time arrives
2. System automatically closes sprint
3. Participants see "Sprint Closed" message
4. All action buttons disabled
5. Final ranking displayed
6. Creator can add notes and archive topics

## 18. Non-Functional Requirements

### 18.1 Performance
- Page load time < 2 seconds on 3G
- Topic list renders < 500ms for 100 topics
- Support action response < 200ms
- Search results < 500ms

### 18.2 Security
- Admin tokens hashed with bcrypt
- Fingerprints hashed before storage
- HTTPS required for all connections
- CSRF protection on all forms
- Rate limiting on all endpoints
- Input sanitization to prevent XSS

### 18.3 Privacy
- Participant identities not exposed unless conduct violation
- Fingerprints stored as hashes only
- Emails not shared or sold
- No third-party tracking scripts
- Clear privacy policy

### 18.4 Reliability
- 99% uptime target
- Graceful degradation if services fail
- Data backup every 24 hours
- Automatic sprint closure even if server restarts

### 18.5 Scalability
- Support 1000 participants per sprint
- Support 500 topics per sprint
- Support 100 concurrent sprints
- Database queries optimized for large datasets

## 19. MVP Acceptance Criteria

The MVP is complete when all of the following are true:

1. Anyone can create a sprint without an account and receive admin URL
2. Sprint creator can edit settings before start date
3. Visitors can browse topics and notes without identifying
4. On first action, participant identifies with name (and email if required)
5. Participant receives random pseudonym
6. Browser fingerprinting prevents multiple identities per device
7. Participant receives configurable support budget (1-10, default 5)
8. Participant cannot place more than 2 supports on one topic
9. Participant can create topics (200-500 chars with helpful counter)
10. Similar topics are suggested before publishing
11. Participant can add one editable note per topic (max 300 chars)
12. Topics and notes can be reported
13. Creator can remove content and reveal identity for conduct violations
14. Creator can add notes to topics
15. Creator can archive topics (returns supports)
16. Topic creators can flag their own topics as possible duplicates
17. Sprint automatically closes at end date
18. After close, board is read-only with final ranking
19. Mobile experience is smooth and functional

## 20. Recommended UI Copy

These express the intended mental model:

- "Weigh-in sprint" not "campaign" or "poll"
- "Support" not "vote" or "token"
- "Topic" not "issue" or "proposal"
- "Add context" not "comment"
- "Sprint closes in X days"
- "You have 5 supports" and "Up to 2 supports per topic"
- "You are Green Porcupine" (pseudonym assignment)
- "This is a quick community pulse, not a formal vote"
- "Write more please" / "Perfect" / "Too much" (character counter)
- "Possible duplicate" or "May overlap with" (duplicate flag badge)

## 21. Future Enhancements (Post-MVP)

Intentionally postponed:
- Creator accounts with dashboard of all sprints
- Email notifications for sprint start/close
- Export results to CSV/PDF
- Advanced analytics (support distribution, participation rate)
- Custom pseudonym lists (e.g., tree names, color names)
- Topic categories or tags
- Participant profile pages
- Support history timeline
- Multi-language support
- Integration with Slack/Discord for sharing
- Scheduled sprint templates
- Bulk topic import

---

This specification defines the MVP baseline for Weigh-In Sprint. Implementation should preserve the core simplification goals: fast setup, easy participation, clear prioritization, and consolidated feedback.
