# School Feedback Run — Compact Functional Specification

## 1. Purpose

This product is a time-limited feedback run for schools that want a quick, low-friction read on the main issues families care about.

It is not a permanent forum and not a formal voting system. It is a lightweight signal-gathering tool.

A feedback run lasts for a fixed period, such as 2 weeks. During that time, participants can:
- browse existing topics,
- create short new topics,
- allocate and reallocate support points,
- add one editable note per topic.

At the end of the run, the board becomes read-only and the school sees the ranked topics plus the notes attached to them.

## 2. Product Principles

1. **Fast to start.** A school should be able to launch a run in minutes.
2. **Browse first.** Participants can read the board before identifying themselves.
3. **First-action lightweight identification.** Identity is only requested when a participant first tries to act.
4. **Time-boxed.** Every run has a defined start and end date.
5. **Low-friction prioritization.** Participants have a small number of movable supports.
6. **Short topics, focused signal.** Topics are intentionally brief.
7. **Nuance without chaos.** Each participant may add one editable note per topic instead of long open-ended discussion.
8. **Rough signal, not perfect enforcement.** The goal is a useful read on priorities, not enterprise-grade identity assurance.

## 3. MVP Scope

### Included
- create a school feedback run
- public shareable run link
- run start and end dates
- topic browsing
- first-action participant identification
- short topic creation
- 5 movable supports per participant
- max 2 supports per topic per participant
- one editable participant note per topic
- duplicate topic suggestions
- topic and note reporting
- moderator removal of topics and notes
- automatic run closure and read-only state
- optional school closing note

### Excluded
- persistent school accounts for families
- household weighting by number of children
- threaded comments
- comment voting
- edit proposals
- topic statuses
- email notifications
- archival workflow during an active run
- long-form discussion forums
- attachments
- analytics beyond basic ranking and counts

## 4. Core Concepts

### 4.1 Feedback Run
A feedback run is a temporary board created by a school for a specific time window.

Each run contains:
- title,
- intro text,
- open date/time,
- close date/time,
- shareable URL,
- support budget per participant,
- optional access code,
- topics,
- participant notes,
- moderation state.

### 4.2 Topic
A topic is a short issue or suggestion submitted by a participant.

Each topic contains:
- short text body,
- support count,
- participant notes,
- created timestamp,
- last activity timestamp,
- moderation state.

### 4.3 Participant Note
A participant note is one editable piece of additional information attached by a participant to a topic.

The note exists to add examples, clarification, or nuance. It is not a threaded comment.

## 5. Roles

### 5.1 Visitor
A visitor can:
- open the run link,
- read the intro,
- browse topics,
- view support counts,
- read visible participant notes,
- see whether the run is open or closed.

A visitor cannot:
- create topics,
- add support,
- add notes,
- report content.

### 5.2 Participant
A participant is a person taking part in the run after lightweight identification.

A participant can:
- create topics,
- add and remove support,
- move support between topics,
- add one note per topic,
- edit their own note while the run is open,
- report topics and notes,
- view where their 5 supports are currently placed.

### 5.3 Moderator
A moderator is a school-side manager of the run.

A moderator can:
- remove topics,
- remove participant notes,
- post a closing note,
- review reports,
- close the run early if needed.

## 6. Run Setup

### 6.1 Run Creation
A school creates a run by entering:
- run title,
- short intro text,
- start date/time,
- end date/time,
- optional access code.

### 6.2 Shareable Link
Each run gets one shareable public link.

The link can be distributed by the school or shared among parents.

### 6.3 Optional Access Code
A school may define an access code for mild gating.

If enabled, the access code is required only when a visitor first tries to act.

The access code is not a strong security measure. It exists only to reduce casual outsider participation.

## 7. Participant Identification Model

### 7.1 First-Action Trigger
A visitor is prompted for identification only when trying to:
- create a topic,
- add support,
- add a note,
- report content.

### 7.2 Inputs
Minimum default identification fields:
- family name,
- optional access code if enabled.

### 7.3 Session Model
After first identification, the participant is kept active for the duration of the run through a browser session or similar lightweight mechanism.

### 7.4 Trust Model
This identification model is intentionally light. It does not guarantee one real-world household equals one participant identity.

The product should state clearly that results are directional feedback, not a formal election.

### 7.5 Anti-Duplication Controls
To reduce low-effort repeat entry without creating a full account system, MVP should use:
- browser session persistence,
- rate limits,
- optional access code,
- optional simple abuse detection.

## 8. Support Model

### 8.1 Support Budget
Each participant gets exactly 5 active supports for the run.

### 8.2 Per-Topic Cap
A participant may place at most 2 supports on the same topic.

### 8.3 Movable Supports
Supports are freely movable while the run is open.

A participant may:
- add support to a topic,
- remove support from a topic,
- move support from one topic to another.

### 8.4 Closed Run Behavior
Once the run closes:
- support placement is frozen,
- no further support changes are allowed,
- the final ranking becomes fixed.

### 8.5 Support Visibility
Each topic displays total support count.

The specific support placement of an individual participant is not shown publicly.

## 9. Topic Creation and Rules

### 9.1 Topic Format
A topic is a single short text field.

Recommended maximum length: 200 characters.

There is no separate description field in MVP.

### 9.2 Topic Creation Flow
When a participant creates a topic:
1. they enter short topic text,
2. the system checks for similar existing topics,
3. the participant may choose an existing topic instead,
4. or continue and publish the new topic.

### 9.3 Duplicate Suggestions
Duplicate detection should be strong and visible.

The purpose is to reduce fragmentation, not to block legitimate distinct topics.

### 9.4 Topic Limits
Recommended default rate limits:
- max 3 new topics per participant per 24 hours,
- minimum topic length threshold,
- block empty or near-empty topics.

## 10. Participant Notes

### 10.1 Note Purpose
Participant notes exist for:
- examples,
- clarifications,
- extra detail,
- local context.

They are not open discussion threads.

### 10.2 One Note Per Participant Per Topic
Each participant may attach one note to each topic.

### 10.3 Editable While Open
A participant may edit their own note while the run is open.

### 10.4 Note Length
Recommended maximum note length: 300 to 500 characters.

### 10.5 Visibility
Notes are visible under the topic in a compact list or collapsed section.

### 10.6 No Replies
Participant notes do not support replies, nesting, or voting.

## 11. Moderation and Reporting

### 11.1 Reportable Content
Participants may report topics or notes.

### 11.2 Report Reasons
Minimum report reasons:
- harassment or abuse,
- personal information,
- accusation against a named person,
- off-topic,
- spam,
- duplicate,
- other.

### 11.3 Moderator Removal
Moderators may remove topics or notes that violate policy or degrade usefulness.

### 11.4 Removal Visibility
Removed content should leave a simple tombstone rather than disappearing silently.

### 11.5 Baseline Policy
The platform should prohibit at minimum:
- personal attacks,
- naming individual students in harmful contexts,
- posting personal contact details,
- threats or abusive language,
- spam,
- irrelevant content.

## 12. Run Closure

### 12.1 Automatic Closure
At the configured end date/time, the run closes automatically.

### 12.2 Effects of Closure
When closed:
- topics become read-only,
- notes become read-only,
- support changes are disabled,
- no new participation actions are allowed,
- the board remains visible.

### 12.3 Optional School Closing Note
A moderator may add one closing note at the top of the run after closure.

This note may summarize what the school saw or what will happen next.

## 13. Sorting and Discovery

### 13.1 Default Ordering
Default order while open:
1. topics sorted by active support count descending,
2. ties broken by most recent activity.

### 13.2 Closed Ordering
After closure, default order remains by final support count descending.

### 13.3 Search
MVP should support simple keyword search over topic text.

## 14. UX Requirements

### 14.1 Home Screen
The run home screen should clearly show:
- run title,
- intro,
- open/closed state,
- closing countdown if open,
- topic list,
- support counts.

### 14.2 Participant State
A participant should always be able to see:
- how many supports remain unassigned,
- where assigned supports are currently placed.

### 14.3 Action Simplicity
Every core action should be one or two steps at most:
- support,
- move support,
- create topic,
- add note.

### 14.4 Mobile First
The product must work well in a mobile browser because most school participants will access it from phones.

## 15. Data Model Summary

### Feedback Run
- id
- school_id or owner_id
- title
- intro_text
- public_url
- access_code_nullable
- starts_at
- ends_at
- is_closed
- closing_note_nullable
- created_at

### Participant Session
- id
- run_id
- family_name
- session_identifier
- created_at
- last_seen_at
- status

### Topic
- id
- run_id
- created_by_participant_id
- body
- support_total
- is_removed
- created_at
- updated_at

### Participant Note
- id
- run_id
- topic_id
- participant_id
- body
- is_removed
- created_at
- updated_at

### Support Allocation
- id
- run_id
- topic_id
- participant_id
- support_count_for_participant_topic
- created_at
- updated_at

### Report
- id
- run_id
- reporter_participant_id
- target_type
- target_id
- reason_code
- free_text
- created_at
- resolved_at

## 16. Validation Rules

### Participant Rules
- one active lightweight participant session per browser/device context,
- family name required,
- access code required only if enabled.

### Support Rules
- 5 active supports total per participant,
- max 2 supports on one topic,
- no support actions after closure.

### Topic Rules
- non-empty,
- max 200 characters,
- topic creation allowed only while open.

### Note Rules
- max one note per participant per topic,
- editable only while run is open,
- no replies.

## 17. Acceptance Criteria

The MVP is complete when all of the following are true:

1. A school can create a feedback run with a title, intro, dates, and optional access code.
2. The run has a shareable public link.
3. Visitors can browse topics and notes without identifying themselves.
4. On first action, a participant can identify with family name and optional access code.
5. Each participant receives 5 movable supports.
6. A participant cannot place more than 2 supports on one topic.
7. A participant can create topics up to 200 characters.
8. Similar topics are suggested before publishing a new one.
9. A participant can add one editable note per topic.
10. Topics and notes can be reported.
11. Moderators can remove topics and notes.
12. At run close, the board becomes read-only automatically.
13. Final topic order is preserved by support count.
14. The product clearly presents itself as a temporary feedback run, not a formal voting process.

## 18. Recommended Copy Concepts

- "Feedback run"
- "Support" rather than "token"
- "Add context" rather than "comment"
- "Closes in X days"
- "You have 5 supports"
- "Up to 2 supports per topic"
- "This is a quick community pulse, not a formal vote"

## 19. Strategic Positioning

This version is intentionally optimized for:
- easy setup,
- fast school adoption,
- parent-friendly participation,
- rough but useful prioritization.

It should be presented as a short, temporary, low-friction listening tool rather than a standing governance platform.

