# Functional Specification

## Purpose

Weigh-In Sprint is a time-boxed feedback collection tool that allows one person to create a campaign, gather prioritized feedback from a closed group, and view consolidated results.

It is optimized for:
- **Fast setup** — Create a sprint in minutes
- **Easy participation** — Browse first, identify on first action
- **Clear prioritization** — Limited supports force meaningful choices
- **Consolidated feedback** — Topics, supports, and contextual notes in one view

## Product Principles

1. **One-person setup** — Anyone can create a sprint without creating an account
2. **Browse first** — Participants can read everything before identifying themselves
3. **First-action identification** — Identity is requested only when a participant first tries to act
4. **Time-boxed** — Every sprint has a defined start and end date
5. **Anonymous participation** — Random pseudonyms protect identity while allowing conversation
6. **Low-friction prioritization** — Participants have a small number of movable supports
7. **Focused signal** — Short topics with optional contextual notes, not threaded discussions
8. **Rough signal, not perfect enforcement** — Useful directional feedback, not enterprise-grade identity assurance

## MVP Scope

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

## User Roles

### Visitor
A visitor is anyone viewing the sprint without having identified themselves.

**Can:**
- Open the sprint link
- Read the welcome message
- Browse topics
- View support counts
- Read participant notes
- See whether the sprint is open or closed
- See time remaining until close

**Cannot:**
- Create topics
- Add supports
- Add notes
- Report content
- See their own support allocation

### Participant
A participant is someone who has identified themselves to take part in the sprint.

**Can:**
- Create topics (200-500 characters)
- Add and remove supports
- Move supports between topics
- Add one note per topic
- Edit their own note while the sprint is open
- Report topics and notes
- View where their supports are currently placed
- See their assigned pseudonym

**Cannot:**
- Edit topics after creation
- Reply to notes
- See other participants' real identities
- See who placed supports on which topics
- Access admin functions

### Sprint Creator
The sprint creator is the person who created the sprint and holds the admin link.

**Can:**
- Edit sprint details before start date
- View all topics and notes
- Add one note per topic (visible as "Sprint Creator")
- Archive topics (returns supports to participants)
- Remove topics and notes for conduct violations
- Reveal participant identity when conduct code is violated
- View reports
- Close the sprint early if needed
- View final results after closure

**Cannot:**
- See participant identities unless conduct code is violated
- Edit participant-created content
- Manipulate support counts
- Participate as a regular participant (separate role)

## Sprint Setup

### Sprint Creation
Anyone can create a sprint by entering:
1. **Sprint title** (required, max 100 characters)
2. **Welcome message** (required, max 500 characters)
3. **Start date/time** (required, must be future or now)
4. **End date/time** (required, must be after start)
5. **Support budget** (optional, 1-10, default 5)
6. **Email verification** (optional, checkbox, default off)

After creation, the creator receives:
- **Shareable sprint URL** — For participants
- **Admin URL** — Magic link with admin token for creator access

### Admin Link Security
The admin token:
- Is a cryptographically secure random string
- Is the only authentication mechanism for the creator
- Should be treated as a password
- Cannot be regenerated (if lost, creator loses admin access)
- Is not stored in plain text (hashed in database)

### Sprint Editing
Before the start date, the creator can edit all settings.
After the start date, all settings are locked.

## Participant Identification

### First-Action Trigger
A visitor is prompted for identification only when attempting to:
- Create a topic
- Add support to a topic
- Add a note to a topic
- Report a topic or note

### Identification Inputs
**Default mode (name only):**
- Name (required, max 50 characters)

**Email verification mode:**
- Name (required, max 50 characters)
- Email (required, valid format)
- Verification code sent to email

### Browser Fingerprinting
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

### Pseudonym Assignment
On successful identification, the system:
1. Generates a random pseudonym (adjective + animal)
2. Ensures uniqueness within the sprint
3. Displays the pseudonym to the participant
4. Uses the pseudonym on all participant-created content

Example pseudonyms: Green Porcupine, Highland Manta, Crimson Falcon, Azure Elephant, Golden Sparrow

### Session Persistence
After identification:
- Session is stored in browser (cookie/localStorage)
- Session remains active for sprint duration
- Session includes participant ID and pseudonym
- Clearing browser data requires re-identification
- Re-identification from same fingerprint restores same pseudonym

### Email Verification Flow
When email verification is enabled:
1. Participant enters name and email
2. System sends 6-digit verification code
3. Participant enters code within 15 minutes
4. On success, session is created and pseudonym assigned
5. Email is stored but not displayed publicly

### Anti-Gaming Controls
To reduce abuse without heavy authentication:
- One fingerprint = one participant per sprint
- Rate limits on topic creation (3 per 24 hours)
- Rate limits on note creation (10 per 24 hours)
- Rate limits on support moves (20 per 24 hours)
- Duplicate fingerprint attempts logged for review

## Support Model

### Support Budget
Each participant receives a configurable number of supports (1-10, default 5).

The support budget:
- Is set by the sprint creator at creation
- Applies to all participants in that sprint
- Cannot be changed after sprint starts
- Is fully allocated or partially allocated at participant's discretion

### Per-Topic Cap
A participant may place at most 2 supports on the same topic.

This cap:
- Is fixed (not configurable)
- Prevents one topic from monopolizing one participant's budget
- Encourages distribution across multiple topics

### Support Actions
While the sprint is open, a participant may:
- **Add support** — Place 1 or 2 supports on a topic
- **Remove support** — Take back supports from a topic
- **Move support** — Remove from one topic and add to another
- **View allocation** — See where all their supports are currently placed

**Button behavior:**
- Support buttons disable for 1 second after click to prevent duplicate requests

### Support Visibility
Each topic displays:
- **Total support count** — Sum of all supports from all participants

Not visible:
- Which participants placed supports
- How many supports each participant placed
- Support allocation history

### Archived Topics and Supports
When a creator archives a topic:
- All active supports on that topic are removed
- Supports are immediately returned to participants
- Topic remains visible with archive label
- Historical support count is preserved and displayed
- Topic becomes read-only

### Closed Sprint Behavior
When the sprint closes:
- Support placement is frozen
- No further support changes allowed
- Final ranking becomes fixed
- Participants can still view their allocation

## Topic Creation and Rules

### Topic Format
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

### Duplicate Detection
Before publishing a new topic, the system:
- Analyzes topic text for semantic similarity
- Searches existing topics using keyword matching and embeddings
- Shows top 3-5 similar topics if found
- Displays similarity score or explanation
- Allows participant to choose existing topic or proceed

This is advisory, not mandatory. Participants can always proceed with creation.

### Topic Editing
Topics cannot be edited after creation by anyone.

Clarification and amendment should happen through participant notes.

### Topic Rate Limits
Per participant:
- Maximum 3 new topics per 24 hours
- Minimum 30 seconds between topic creations
- Block empty or whitespace-only topics

### Topic Self-Flagging as Duplicate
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

## Participant Notes

### Note Purpose
Participant notes exist for:
- Providing examples
- Adding clarification
- Sharing extra detail
- Offering local context

They are not threaded comments or discussions.

### One Note Per Participant Per Topic
Each participant may attach one note to each topic.

If a participant adds a note:
- They can edit it while the sprint is open
- They cannot delete it (only edit to blank)
- It displays their pseudonym
- It appears in the topic's note list

### Note Length
Recommended maximum: 300 characters

Character counter with labels:
- 0-300: Character count shown
- 300+: "Cannot write more" (input blocked)

### Note Display
Notes appear under the topic in a list:
- Sorted by creation time (newest first) or support count of note author
- Show pseudonym of note author
- Show timestamp
- Show "edited" indicator if modified
- Collapsed by default if many notes (e.g., "Show 12 more notes")

### Note Editing
A participant can edit their own note:
- While the sprint is open
- Unlimited times
- Edit indicator appears after first edit
- No edit history visible to others

### Creator Notes
The sprint creator can add one note per topic:
- Displayed as "Sprint Creator" (not a pseudonym)
- Visually distinct (different background color or icon)
- Can be added during or after the sprint
- Can be edited anytime by creator
- Useful for acknowledging, clarifying, or responding

## Moderation and Conduct Enforcement

### Conduct Code
The platform enforces a baseline conduct code prohibiting:
- Personal attacks or harassment
- Doxxing or sharing personal contact information
- Naming individuals in harmful contexts
- Threats or abusive language
- Spam or irrelevant content
- Impersonation attempts

### Reporting System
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

### Report Handling
When a report is submitted:
- Creator sees it in admin panel
- Report includes reporter pseudonym, target content, reason, timestamp
- Creator can review and take action

### Creator Actions
The creator can:
- **Remove topic** — Topic shows tombstone "Removed for conduct violation"
- **Remove note** — Note shows tombstone "Removed for conduct violation"
- **Reveal identity** — If conduct code violated, creator can see:
  - Participant's real name
  - Email (if verified)
  - Browser fingerprint details
  - All content created by that participant

### Removal Tombstones
Removed content leaves a visible tombstone:
- "This topic was removed for violating the conduct code"
- "This note was removed for violating the conduct code"
- Supports on removed topics are returned to participants
- Tombstone remains visible for transparency

### Identity Reveal Process
When creator reveals a participant's identity:
1. Creator clicks "Reveal Identity" on a report or content item
2. System shows confirmation warning
3. On confirm, creator sees participant's real name, email, fingerprint summary, and all their content
4. Action is logged internally
5. Participant is not notified

## Sprint Lifecycle

### Sprint States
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

### Automatic Closure
At the configured end date/time:
- Sprint automatically transitions to closed state
- All participant actions are disabled
- Support allocations are frozen
- Topics and notes become read-only
- Board remains visible

### Creator Actions After Closure
After a sprint closes, the creator can:
- View final ranked topics
- Add or edit creator notes on topics
- Archive individual topics (returns supports, adds tombstone)
- Export results (future feature)
- Archive entire sprint

### Topic Archival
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

## Sorting, Discovery, and Display

### Default Topic Order
**During active sprint:**
1. Active topics sorted by support count (descending)
2. Ties broken by most recent activity timestamp
3. Archived topics at the end

**After sprint closes:**
1. Topics sorted by final support count (descending)
2. Ties broken by most recent activity timestamp
3. Archived topics at the end

### Topic List Display
Each topic in the list shows:
- Topic text (truncated if long, click to expand)
- Support count (prominent)
- Number of notes
- Creator pseudonym
- Time since creation or last activity
- Archive label (if archived)

### Search
MVP should support simple keyword search:
- Search over topic text only
- Case-insensitive
- Highlight matching terms
- Filter topic list to matches

### Filters
Basic filtering options:
- All topics
- Active topics only
- Archived topics only
- My topics (topics I created)
- Topics I supported

### Participant Dashboard
Identified participants see a dashboard showing:
- Supports remaining: X of Y
- Topics I've supported (with support count per topic)
- Topics I've created
- Notes I've added

## User Experience Requirements

### Sprint Home Screen
The sprint home screen displays:
- Sprint title (large, prominent)
- Welcome message
- Sprint state indicator (Scheduled/Active/Closed)
- Time remaining (if active) or "Closed" label
- Topic list
- Create Topic button (if active and identified)
- Search and filter controls

### Mobile-First Design
All core flows must work cleanly on mobile:
- Responsive layout
- Touch-friendly buttons (min 44px)
- Readable text without zooming
- Minimal scrolling for key actions
- Fast load times

### Action Simplicity
Every core action should be 1-2 steps:
- **Support a topic:** Click support button → confirm
- **Create topic:** Click create → enter text → publish
- **Add note:** Click add note → enter text → save
- **Move support:** Click remove → click add on different topic

### Visual Feedback
The system should provide clear feedback:
- Support count updates immediately
- "Supports remaining" updates in real-time
- Success messages for actions
- Error messages for validation failures
- Loading states for async operations

### Accessibility
Minimum accessibility requirements:
- Semantic HTML
- ARIA labels where needed
- Keyboard navigation support
- Color contrast meeting WCAG AA
- Screen reader friendly

### Contextual Help System
The platform provides contextual help through (?) icons placed strategically throughout the interface.

**Help Icon Behavior:**
- **Mouseover:** Shows brief tooltip (1-2 sentences) explaining the feature
- **Click:** Opens detailed manual in new tab/modal, scrolled to relevant section
- **Visual style:** Small (?) icon, subtle but discoverable, consistent placement

**Help Icon Locations:**
1. Support Button
2. Create Topic Button
3. Topic Character Counter
4. Add Note Input
5. Pseudonym Display
6. Support Budget Display
7. Report Button
8. Sprint Timer
9. Email Verification Prompt
10. Archive Topic Button (creator only)
11. Flag as Duplicate Button (topic owner only)

## Validation Rules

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
