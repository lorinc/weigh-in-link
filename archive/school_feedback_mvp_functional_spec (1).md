# School Feedback Platform — MVP Functional Specification

## 1. Purpose

This product lets families in a school community surface, discuss, and prioritize school-related topics in a way that is simple for families, lightweight for schools, and resistant to obvious abuse.

The MVP is intentionally narrow. It is not a full forum, not a petition platform, and not a case-management system. Its job is to:

- let families browse school topics without friction,
- let households create and support topics after lightweight signup,
- help schools see which topics have the most current support,
- let schools respond publicly through a pinned school comment,
- allow moderation, duplicate merging, and archival.

## 2. Product Principles

1. **Browse first.** No login is required to read topics and comments.
2. **First-action signup.** Registration happens only when a household first tries to create a topic, comment, or add support.
3. **One household, one account.** The account represents the household, not individual parents or students.
4. **Simple prioritization.** Households have a small number of active supports rather than monthly tokens.
5. **Anonymous participation.** Topic and comment authors are anonymous to the school and to other households.
6. **Moderated, not crowd-governed.** The core text of a topic is maintained by moderators, not by edit voting.
7. **Visible school response.** The school may pin one official school comment per topic.
8. **No notifications in MVP.** All discovery is in-product.

## 3. MVP Scope

### Included

- School creation and setup
- Public school topic board
- Household signup and login
- Topic creation
- Commenting
- Active support allocation
- Duplicate detection and moderator merge
- Topic moderation and comment moderation
- Topic archival
- Pinned school comment
- Reporting abusive or disallowed content
- Moderator visibility into used student emails

### Excluded

- Email notifications
- Status workflow labels such as New / Planned / Done
- Comment voting
- Topic edit proposals and edit voting
- Household weighting by number of children
- Passwordless login
- Per-parent accounts inside a household
- School analytics beyond basic counts
- Private messaging
- Attachments in topics or comments

## 4. Core Roles

### 4.1 Visitor
A visitor is any unauthenticated user viewing a school board.

A visitor can:
- browse topics,
- open topics,
- read comments,
- see support counts,
- see whether a topic is archived,
- see the pinned school comment if present.

A visitor cannot:
- create topics,
- comment,
- add or remove support,
- report content.

### 4.2 Household
A household is the unit of participation.

A household can:
- create topics,
- comment,
- add support,
- remove support,
- move support between topics,
- report topics or comments,
- view where its 5 active supports are currently allocated.

A household cannot:
- see other households’ identities,
- see student emails used by other households,
- moderate content,
- pin school comments,
- merge topics,
- archive topics.

### 4.3 Moderator
A moderator is a school-authorized manager of a school board.

A moderator can:
- remove topics,
- remove comments,
- archive topics,
- merge topics,
- edit topic title and description,
- pin or replace the pinned school comment,
- view the list of used student emails,
- see reports.

A moderator cannot:
- see household identity in normal browsing contexts,
- impersonate households.

### 4.4 School Owner
The school owner is the primary administrative account for a school board.

The owner can do everything a moderator can, and also:
- manage moderators,
- manage school settings,
- rotate the school secret.

## 5. School Setup

### 5.1 School Creation
A school representative creates a school board by:
- claiming a school name,
- creating a school owner account,
- receiving a public school board URL,
- defining a school secret used for first-time household registration.

### 5.2 School URLs
Each school has one public board URL.

The public board URL:
- can be shared with all families,
- does not grant household privileges by itself,
- is the main entry point for browsing and participation.

### 5.3 School Secret
Each school has one school secret used only during first-time household registration.

The school secret:
- is distributed by the school to families,
- is required for new household account creation,
- is not required for browsing,
- is not required for later household logins,
- may be rotated by the school owner.

Changing the school secret does not invalidate existing household accounts.

## 6. Household Authentication and Identity

### 6.1 Registration Trigger
A visitor is prompted to register only when attempting one of the following actions:
- create a topic,
- add a comment,
- add support to a topic,
- report a topic or comment.

### 6.2 Registration Inputs
On first registration, the user must provide:
- school secret,
- student email,
- household email,
- password.

### 6.3 Registration Validation
The system validates:
- the school secret matches the selected school,
- the student email has not already been used for another household account in that school,
- the household email is not already in use within that school.

### 6.4 Student Email Semantics
Student email is used only for initial eligibility verification.

After successful registration:
- the student email is stored internally,
- the student email is not used for normal login,
- the student email is not displayed publicly,
- moderators may view the list of used student emails.

Student email exists to reduce duplicate household creation and provide school-side auditability.

### 6.5 Household Login
Subsequent household login uses:
- household email,
- password.

### 6.6 Password Reset
MVP password reset uses the household email.

### 6.7 Anonymity
For normal board usage:
- households are anonymous to other households,
- households are anonymous to moderators and school staff,
- the system operator may retain internal identity linkage for abuse handling.

Topics and comments should display an anonymous author label rather than a household name.

## 7. Support Model

### 7.1 Active Supports
Each household has exactly 5 active supports.

Supports are:
- always available once the household account exists,
- not tied to time periods,
- movable at any time,
- counted only while actively placed on non-archived topics.

### 7.2 Per-Topic Cap
A household may place at most 2 supports on the same topic.

### 7.3 Support Actions
A household may:
- place support on a topic,
- increase support on a topic up to the per-topic cap,
- remove support from a topic,
- reallocate support to another topic.

### 7.4 Support Visibility
Each active topic displays:
- total active supports.

Support allocation by specific household is never publicly visible.

### 7.5 Archived Topics and Support
When a topic is archived:
- all active supports on that topic are automatically removed,
- those supports are immediately returned to the households that placed them,
- the topic becomes read-only,
- the topic remains visible,
- the topic is sorted after active topics.

Archived topics should also display a historical support total to preserve context.

## 8. Topics

### 8.1 Topic Definition
A topic is the main object representing an issue, suggestion, complaint, or proposal.

Each topic contains:
- title,
- description,
- discussion thread,
- support count,
- archive state,
- optional pinned school comment,
- topic history metadata.

### 8.2 Topic Creation
A household creates a topic by submitting:
- title,
- description.

There is no separate explanation field.

### 8.3 Topic Creation Constraints
The topic creation flow must:
- be short,
- encourage concise titles,
- suggest similar existing topics before final submission,
- prevent empty or trivially short submissions.

### 8.4 Duplicate Detection
Before publishing a new topic, the system should suggest similar existing topics.

The user may then either:
- open an existing similar topic,
- support an existing similar topic,
- continue creating a new topic.

This duplicate detection is advisory, not mandatory.

### 8.5 Topic Editing by Moderators
Moderators may edit title and description for clarity, consolidation, or policy compliance.

When a moderator edits a topic:
- the previous version must remain traceable in topic history,
- a visible system note or moderator note must indicate the topic was edited,
- edits should be attributable internally to the moderator account.

### 8.6 Topic Editing by Households
MVP default:
- households do not directly edit topics after creation,
- clarification and amendment should happen through comments,
- moderators may apply changes to the topic based on comments.

## 9. Comments

### 9.1 Comment Purpose
Comments exist for:
- clarification,
- examples,
- extra context,
- discussion relevant to the topic.

Comments are not a voting mechanism.

### 9.2 Comment Creation
A logged-in household may add a comment to any active topic.

### 9.3 Comment Voting
Not included in MVP.

### 9.4 Comment Editing
MVP default:
- households may edit their own comment for a brief grace period of 15 minutes,
- after that, the comment becomes fixed except for moderator actions.

### 9.5 Comment Removal by Household
MVP default:
- households may delete their own comment during the same 15-minute grace period if there are no replies to it,
- after that, only moderators may remove it.

### 9.6 School Comment
A moderator may pin one official school comment per topic.

The pinned school comment:
- appears at the top of the topic discussion area,
- is visually distinct from ordinary comments,
- may be added, edited, replaced, or removed by moderators,
- is the school’s only official communication mechanism in MVP.

If a topic is archived, the archive justification must appear as the pinned school comment.

## 10. Archival

### 10.1 Archive Purpose
Archival is used to retire a topic from active prioritization while preserving public visibility and institutional memory.

### 10.2 Archive Effects
When a moderator archives a topic:
- the topic becomes read-only,
- households can no longer comment,
- households can no longer place support on it,
- active supports are removed and returned to households,
- the topic remains accessible by direct URL,
- the topic is listed after all active topics.

### 10.3 Archive Justification
Archiving requires a justification.

The justification must be published as the pinned school comment on that topic.

### 10.4 Archived Tombstone
An archived topic remains visible with a tombstone-style state, including:
- archive label,
- pinned archive justification,
- historical support total,
- original discussion history.

## 11. Duplicate Merging

### 11.1 Merge Authority
Only moderators may merge topics.

### 11.2 Merge Direction
A moderator merges source topic A into destination topic B.

### 11.3 Merge Effects
On merge:
- all active supports on A are transferred to B,
- per-household support caps must still be enforced,
- if a transfer would exceed the household’s 2-support cap on B, excess supports are returned to the household,
- topic A becomes a locked redirect/tombstone page,
- topic A displays a notice that it was merged into B,
- the URL for A remains valid and redirects or links clearly to B.

### 11.4 Comments on Merged Source Topic
MVP default:
- comments on A remain visible on A’s tombstone page for historical traceability,
- new discussion continues only on B.

### 11.5 Pinned School Comment on Merged Source Topic
If A had a pinned school comment, it remains visible on A’s tombstone page unless manually removed by a moderator.

## 12. Moderation and Policy Enforcement

### 12.1 Reportable Content
Any logged-in household may report a topic or comment.

### 12.2 Report Reasons
MVP should support at least these report reasons:
- harassment or abuse,
- personal information,
- accusation against a named individual,
- off-topic,
- spam,
- duplicate,
- other.

### 12.3 Moderator Actions
Moderators may:
- remove a topic,
- remove a comment,
- archive a topic,
- merge topics,
- edit topic title and description,
- pin or edit school comments.

### 12.4 Removal Semantics
Removed content should leave a tombstone rather than vanish silently.

A removed topic or comment tombstone should indicate that content was removed by moderation, without exposing internal reasoning beyond an optional policy label.

### 12.5 Policy Baseline
Schools using the platform should agree to baseline moderation rules that prohibit at minimum:
- doxxing or personal contact details,
- naming or targeting individual students,
- naming or accusing private individuals in a harmful way,
- abusive or threatening language,
- spam,
- irrelevant campaigning unrelated to school life.

## 13. Sorting, Discovery, and Listing

### 13.1 Default Topic Order
Default board order is:
1. active topics sorted by active support count descending,
2. archived topics at the end.

### 13.2 Secondary Ordering
For ties within the same support count, use most recently active first.

### 13.3 Filters
MVP should allow basic filtering for:
- active only,
- archived only,
- all topics.

### 13.4 Search
MVP should support keyword search over:
- title,
- description.

## 14. Topic and Comment Visibility Model

### 14.1 Public Visibility
The school board is public to anyone with the school board URL unless the school later chooses a private-deployment model outside MVP.

### 14.2 Author Display
Topics and comments do not display household names.

### 14.3 Moderator Visibility
Moderators may view:
- topic and comment content,
- reports,
- the list of student emails already used for account creation.

Moderators do not see the household author identity in ordinary topic or comment presentation.

## 15. Auditability and History

The system must preserve enough visible history to avoid “silent rewriting.”

MVP must keep a visible or semi-visible trace for:
- moderator edits to topic title or description,
- topic archival,
- topic merge,
- content removal.

This trace may be implemented using system messages inside the discussion or a dedicated topic history panel.

## 16. Rate Limits and Abuse Controls

MVP should implement basic anti-abuse controls.

Recommended defaults:
- maximum 3 new topics per household per 24 hours,
- maximum 20 comments per household per 24 hours,
- maximum 20 support moves per household per 24 hours,
- temporary cooldowns on repeated failed login attempts,
- temporary cooldowns on repeated invalid school-secret attempts.

These values may be configurable per school later, but not necessarily in MVP UI.

## 17. Key User Flows

### 17.1 Browse Topics
1. Visitor opens school board URL.
2. Visitor sees active topics ranked by support.
3. Visitor opens a topic.
4. Visitor reads description, comments, support count, and pinned school comment if present.

### 17.2 First Support Attempt
1. Visitor clicks support on a topic.
2. Registration/login modal appears.
3. New household enters school secret, student email, household email, and password.
4. System validates uniqueness and creates account.
5. Support is applied immediately.
6. Household sees updated remaining supports.

### 17.3 Topic Creation
1. Logged-in household clicks create topic.
2. Household enters title and description.
3. System suggests similar existing topics.
4. Household chooses to support an existing topic or continue.
5. Topic is created and visible on the board.

### 17.4 Commenting
1. Logged-in household opens a topic.
2. Household writes comment.
3. Comment appears anonymously in the thread.

### 17.5 Moderator Archive
1. Moderator opens topic moderation controls.
2. Moderator selects archive.
3. Moderator enters archive justification.
4. System archives the topic.
5. System returns supports to households.
6. System publishes the archive justification as the pinned school comment.
7. Topic becomes read-only and moves to archived ordering.

### 17.6 Moderator Merge
1. Moderator selects source topic A.
2. Moderator selects destination topic B.
3. System previews merge effects.
4. Moderator confirms.
5. Supports are transferred within cap rules.
6. Source topic becomes a tombstone/redirect page.
7. Destination topic receives the active support state.

## 18. Data Model Summary

### School
- id
- name
- public_url
- school_secret
- created_at
- owner_account_id

### Moderator Role Assignment
- school_id
- user_id
- role_type (owner, moderator)
- created_at

### Household Account
- id
- school_id
- household_email
- password_hash
- created_at
- status

### Student Email Verification Record
- id
- school_id
- household_account_id
- student_email
- created_at
- active_flag

### Topic
- id
- school_id
- created_by_household_id
- title
- description
- is_archived
- archived_at
- archived_by_user_id
- merged_into_topic_id (nullable)
- historical_support_total
- created_at
- updated_at

### Comment
- id
- topic_id
- created_by_household_id or moderator_user_id
- body
- is_pinned_school_comment
- is_removed
- created_at
- updated_at

### Support Allocation
- id
- household_account_id
- topic_id
- support_count_for_household_topic
- created_at
- updated_at

### Report
- id
- reporter_household_id
- target_type
- target_id
- reason_code
- free_text
- created_at
- resolved_at
- resolved_by_user_id

### Topic History Event
- id
- topic_id
- event_type
- actor_type
- actor_id
- payload
- created_at

## 19. Validation Rules

### Household Account Rules
- one household account may not reuse an already-used student email within the same school,
- household email must be unique within the same school,
- household email format must be valid,
- password must meet minimum security requirements.

### Support Rules
- each household has 5 active supports total,
- no topic may receive more than 2 supports from the same household,
- archived topics cannot hold active supports,
- merged topic transfers must preserve cap enforcement.

### Topic Rules
- title required,
- description required,
- archived topics are read-only,
- merged source topics are read-only.

### Comment Rules
- active topics only,
- non-empty body,
- archived or merged source topics do not accept new comments.

## 20. Non-Functional Requirements

### Simplicity
The default interaction model must remain understandable without reading documentation.

### Mobile First
All core flows must work cleanly on mobile browsers.

### Performance
Browsing a school board and opening a topic must feel fast on ordinary school-parent usage patterns.

### Safety
Identity linkage must not be exposed in public UI.

### Auditability
Moderator actions must be recoverable in internal logs.

## 21. Open Post-MVP Items

These are intentionally postponed:
- email notifications,
- school-side status labels,
- richer analytics,
- household profile management,
- household password change UX refinement,
- private school deployment modes,
- file attachments,
- comment threading,
- appeal workflow for moderation,
- per-topic following/bookmarking.

## 22. MVP Acceptance Criteria

The MVP is complete when all of the following are true:

1. A school can create a board and distribute a public URL plus school secret.
2. Visitors can browse topics and comments without logging in.
3. A new household can register using school secret + student email + household email + password.
4. A registered household can log in with household email + password.
5. A household receives exactly 5 active supports and cannot exceed 2 supports on one topic.
6. A household can create topics and comments anonymously.
7. Similar topics are suggested during topic creation.
8. Moderators can edit topic title/description with visible trace.
9. Moderators can merge topics and archive topics.
10. Archiving returns active supports to households.
11. Archiving requires a pinned school comment justification.
12. The board sorts active topics by support count and archived topics at the end.
13. Topic and comment reporting works.
14. Removed content leaves tombstones.
15. Moderators can view the list of used student emails.
16. No statuses and no notifications are present in MVP.

## 23. Recommended UI Copy Concepts

These are not final copy, but they express the intended mental model.

- "Support" rather than "token"
- "Topic" rather than splitting proposal/complaint categories
- "Pinned school comment" as the school’s official visible response
- "Archived" rather than "closed" to signal preserved visibility
- "You have 5 supports" and "Up to 2 supports per topic"

---

This specification defines the MVP baseline. Any implementation should preserve the core simplification goals even if some internal data structures or UI details differ.

