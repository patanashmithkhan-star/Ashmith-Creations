# Ashmith Creations — Product Requirements Document

AC-PRD-001 · Version 1.0 · 13 December 2026

<a id="section-01"></a>

## 1. Document control

Public portfolio and private publishing panel

| Control | Value |
| --- | --- |
| Project and document | Ashmith Creations — Product Requirements Document |
| Document ID and version | AC-PRD-001 / 1.0 |
| Created and last updated | 13 December 2026, India local date |
| Author / decision owner | Product requirements prepared by ChatGPT. Ashmith Creations’ site owner decides product scope and accepts delivery. |
| Status | Engineering handover, owner review pending. The owner selected five launch decisions. Formal approval of this document and release acceptance are pending. |

#### Revision history

| Version | Date | Change and approval |
| --- | --- | --- |
| 1.0 | 13 Dec 2026 | First consolidated issue after two discovery rounds. Confirmed decisions are recorded in §24. |

#### How to use this specification

**Confirmed** means the owner requested or selected the behaviour. **Proposed default** means a reversible product, design or engineering choice supplied here for implementation and testing. **Open** means the named owner still needs to supply a value or make a decision. A release gate identifies when it is needed. Priorities are proposed delivery priorities. Test cases describe expected behaviour of the future product.

## Contents

1. [Document control](#section-01)
2. [Executive summary](#section-02)
3. [Product vision and objectives](#section-03)
4. [Problem statement and market context](#section-04)
5. [Target audience and user personas](#section-05)
6. [Scope and release strategy](#section-06)
7. [User roles and permission matrix](#section-07)
8. [Complete functional requirements](#section-08)
9. [User journeys and workflows](#section-09)
10. [Application pages and UI/UX requirements](#section-10)
11. [Database and data requirements](#section-11)
12. [API and integration requirements](#section-12)
13. [Business rules and system states](#section-13)
14. [Non-functional requirements](#section-14)
15. [Security and privacy requirements](#section-15)
16. [Notifications and communications](#section-16)
17. [Analytics and reporting](#section-17)
18. [Edge cases and exception handling](#section-18)
19. [Assumptions, constraints and dependencies](#section-19)
20. [Risks and mitigation](#section-20)
21. [Deployment and operational requirements](#section-21)
22. [Testing and acceptance criteria](#section-22)
23. [Requirement traceability matrix](#section-23)
24. [Open questions and decision register](#section-24)
25. [Final product handover](#section-25)

Functional requirements and their acceptance scenarios are in §8. The complete traceability matrix is in §23.

<a id="section-02"></a>

## 2. Executive summary

Ashmith Creations gives a visitor one place to discover a short film, follow selected social posts, see editing projects and contact the creator on WhatsApp. A visitor can open a shared project link on a phone without creating an account. The owner uses a private admin panel to keep the portfolio current.

The homepage has four destinations. Stark opens one specific short film with trailers and photographed characters. YouTube opens YouTube destinations. Each Instagram card opens Instagram or YouTube, as chosen by the admin. Edits groups images and embedded videos in projects with a shared description. Personal work and commissioned work are equally eligible.

The first release includes email/password admin access, password reset by email, draft preview, explicit publication, withdrawal and restoration. Adding another film requires the Phase 2 software update. The selected visual reference is the dark desktop/mobile concept with the circular AC monogram and glowing card borders.

<a id="section-03"></a>

## 3. Product vision and objectives

**Vision.** Let someone move from discovering an Ashmith creation to watching it, exploring related work or starting a conversation in a few deliberate actions.

**Mission and value.** The creator curates the way work is presented across platforms. A visitor gets context for the film and edits alongside direct paths to the originals. The admin controls when changes go live.

| Objective | Observable outcome | Measure or acceptance evidence |
| --- | --- | --- |
| Discover the portfolio | A visitor reaches any of the four sections from home on a phone or desktop. | AT-001 covers each route. Gallery activity definitions appear in §17. |
| Understand the work | A visitor sees named characters and can play a supported trailer, or browse a mixed-media project with one description. | AT-002, AT-005 and AT-006 use representative content. |
| Generate enquiries | An interested visitor can open a WhatsApp conversation about a particular project. | AT-007. A click measures intent only. Delivered enquiries require separate evidence. |
| Keep the portfolio current | The admin can privately revise a live item, publish it deliberately and withdraw it if needed. | AT-010 and AT-011 compare public and private views at each step. |

The owner has set no traffic, conversion, revenue or service-level targets. Optional business metrics and proposed engineering targets are identified separately in §§14 and 17.

<a id="section-04"></a>

## 4. Problem statement and market context

The owner described a personal social-marketing website. The product problem is how to present film context, social links and editing work under one identity, while giving the owner direct control of the public selection.

| Current alternative | Visitor task it serves | Opportunity for Ashmith Creations |
| --- | --- | --- |
| Share individual post or video links | Open a known piece on its original platform. | Organize links alongside film character information and related work. |
| Share a profile or channel | Browse one creator’s presence on that service. | Give a visitor a single entry point spanning services and mixed-media projects. |
| Send samples directly in a chat | Discuss work already selected for one person. | Let interested visitors discover projects before opening a WhatsApp conversation. |

These alternatives and pain points are product hypotheses based on the brief. No audience interviews, market-size estimates or competitor benchmarks were supplied. Provider capabilities relevant to delivery were checked on 13 December 2026. Sources and limitations appear in §§12, 14 and 15.

<a id="section-05"></a>

## 5. Target audience and user personas

| Persona | Goals, likely friction and familiarity | Access, frequency and main journey |
| --- | --- | --- |
| U1 · Viewer or follower | Discover the film, recognize a character or reach a social post from a phone. Searching across profiles can add steps. Familiarity with social links is a representative assumption. | Public, anonymous. First visit from home or a shared link and occasional returns. J-01 and J-02. |
| U2 · Prospective collaborator or client | See examples together and ask about a particular edit. A generic enquiry can lose its context. Typical mobile and messaging familiarity is an assumption. | Same public permissions as U1. Opens an edit and then WhatsApp. J-03. |
| U3 · Portfolio administrator | Maintain content, preview changes and remove a public item quickly. May edit from two devices or tabs. Technical expertise and publication frequency are unknown. | Authenticated admin. Maintains the portfolio and recovers account access. J-04 through J-08. |

The public visitor and admin roles come from the owner. U1 and U2 represent different intentions within the same role. The document assigns no invented demographic profiles.

<a id="section-06"></a>

## 6. Scope and release strategy

| Release | Feature inventory | Reason for placement |
| --- | --- | --- |
| MVP · public portfolio | FR-001–FR-005. Four-section home, Stark, both social galleries, Edits index and shareable project detail. | These are the four requested destinations and the entry paths needed to use them. |
| MVP · media and enquiry | FR-006–FR-007. Supported YouTube/Instagram playback inside Stark and Edits, plus a WhatsApp enquiry action. | Visitors need to see work and contact the creator. An original-platform link is a proposed fallback. |
| MVP · admin entry | FR-008–FR-009. Admin-only email/password authentication, sign-out, session revocation and recovery by email. | The owner chose email/password. Public browsing needs no account. |
| MVP · editorial control | FR-010–FR-011. Private drafts and preview, publish, unpublish and restore. | The owner chose a deliberate release workflow. |
| MVP · manage content | FR-012–FR-015. Maintain Stark, both social-card lists, mixed-media projects and safe image uploads. | These make all requested content maintainable through the admin panel. Direct image uploads are the proposed input method. |
| MVP · site information | FR-016. Limited site settings for homepage artwork, About copy and the WhatsApp destination. | Proposed default so routine content and contact changes can use the same publishing workflow. |
| Phase 2 | FR-017. Add film pages, publish them independently and discover additional released films. | Owner decision 1B defers the ability to add films to a later software release. |
| Future, uncommitted | Site-wide search if the catalogue grows. | The selected mockup depicts a search icon. Public search was never requested as a working feature. No schedule or acceptance commitment. |

**Outside the delivery scope.** Visitor accounts, client portals, checkout, subscriptions, lead inboxes, in-site rights approval, social-feed synchronization, raw video uploads, formal review roles, and public self-registration have no owner requirement. Rights clearance takes place outside the site. Hard deletion through the admin UI is outside the proposed MVP workflow. A controlled removal procedure is defined in §§15 and 21.

**Release distinction.** The first release contains a single system-provisioned Stark record. It exposes neither an Add film control nor an operation to create additional films. The later update preserves existing links and the Stark homepage card.

<a id="section-07"></a>

## 7. User roles and permission matrix

Authentication establishes the admin’s identity. Authorization checks the active account, site and requested operation on each protected request. A hidden navigation item grants no permission. An admin visiting a public URL sees the public version.

| Action or resource | Public visitor | Active admin | Ownership and limits |
| --- | --- | --- | --- |
| Read portfolio, images and social destinations | Published only | Published publicly, working copy in admin | Site owner controls editorial records. External rights remain with their holders. |
| Open a video, external link or WhatsApp draft | Yes | Yes | The provider controls its account, playback and messages. |
| Create/edit projects and social cards | No | Yes | Within this portfolio. Drafts and pending assets are private. |
| Edit Stark, including characters and trailers | No | Yes | Single fixed film in MVP. Add another film only in Phase 2. |
| Add/remove media or child items from a draft | No | Yes | Takes public effect at publication. Historic and shared references are protected. |
| Preview, publish, unpublish, restore | No | Yes | One editor-publisher role. No separate approve/reject task. |
| Hard-delete records or transfer site ownership in UI | No | No | Recovery or permanent removal uses the controlled process in §21. |
| Site settings and dashboard | No | Yes | Includes the public contact destination. Admin email and internal audit data are private. |
| Request password reset / use reset link | Can submit an email | Can request reset | Only a valid, unexpired token issued to the registered mailbox can change credentials. |
| Manage users, subscriptions or exports | No | No | Provisioning is operational. The product has no billing, public data export or visitor-account store. |
| Read conversations or private visitor profiles | No | No | WhatsApp handles conversations. The website stores no enquiry messages or visitor profiles. |

**Revocation.** Disabling the admin account or completing a password reset invalidates its existing sessions. The portfolio remains site-owned and published items remain visible until withdrawn. Ownership handover, if needed, requires out-of-band owner verification, controlled reprovisioning and session revocation.

<a id="section-08"></a>

## 8. Complete functional requirements

### FR-001  Homepage and navigation

**Priority**  Critical    **User roles**  Visitor    **Release**  MVP

**Source and defaults**  Owner brief and decision 5A. Exact navigation, fallbacks and breakpoints are proposed defaults.

**Description**  Present four labelled destinations in the selected dark layout with the circular AC monogram.

**Business objective**  Help a first-time visitor find one section without navigating through a social account.

**Entry point**  Home, site logo, or return from a section.

**Preconditions**  The public site is reachable. The standard shell works before settings have been published.

**Trigger**  Open home or select a card or navigation item.

**Main workflow**

1. Read the current public settings and apply safe defaults to missing artwork.
2. Render Stark, YouTube, Instagram and Edits in that order.
3. On selection, open the matching section. Preserve browser Back and keyboard navigation.

**Alternative workflows**  Work jumps to the cards. About jumps to the published biography when present. Contact reaches the WhatsApp area. The mobile menu exposes the same available actions.

**Business rules**  BR-01, BR-02, BR-13. Each named section stays discoverable even when its content is empty.

**Input requirements**  Route or anchor selection, keyboard or pointer input. No visitor form.

**Output requirements**  Four accessible links, visible focus, logo or wordmark, navigation and descriptive card artwork where available.

**Validation rules**  Each card resolves to its own internal route. Images have meaningful text alternatives or are decorative beside equivalent text.

**Permission requirements**  Anonymous public read. No account or session prerequisite.

**Data requirements**  Read the live settings revision and public assets. Browsing creates no portfolio records.

**Success behaviour**  The chosen section opens and the browser Back action returns to the previous view.

**Failure behaviour**  Missing artwork uses a labelled fallback. A page-load failure offers Retry.

**Edge cases**  Narrow screens stack the cards. Slow images reserve their space. A withdrawn film still has a safe public unavailable state.

**Dependencies**  Public settings projection, responsive navigation, released brand assets.

**Acceptance criteria**

- **AT-001a**  Given a clean mobile browser, when the visitor selects each of the four cards, then each named section opens without a login prompt.
- **AT-001b**  Given absent card artwork, when home loads at desktop width, then all four labels and working links remain visible and keyboard accessible.

**Related requirements**  FR-002, FR-003, FR-004, FR-005, FR-016

### FR-002  Stark film details

**Priority**  Critical    **User roles**  Visitor    **Release**  MVP

**Source and defaults**  Owner brief, first interview answer 4 and decision 1B. Empty group wording is proposed.

**Description**  Present the specific short film Stark with its information, ordered trailers and character photographs.

**Business objective**  Give viewers enough context to understand the film and recognize its characters.

**Entry point**  Stark homepage card or the permanent /stark address.

**Preconditions**  A released film revision is available for the full experience.

**Trigger**  Open the film page.

**Main workflow**

1. Resolve the fixed Stark record and its live revision.
2. Render title, synopsis, optional poster, trailer entries and ordered character names with their photos.
3. Pass a chosen trailer to the embedded playback flow.

**Alternative workflows**  A direct link works without home. Empty groups have short local messages and do not hide the published synopsis.

**Business rules**  BR-01, BR-03, BR-06. Stark retains its identity in both releases.

**Input requirements**  Public film route and optional trailer selection.

**Output requirements**  A single-film page, a named trailer control per entry and a name/photo pairing per character.

**Validation rules**  Resolve child rows from the same live revision. Use approved image derivatives and supported video references.

**Permission requirements**  Public reads only the live revision, including through deep links.

**Data requirements**  Read film, character and trailer data together. No visitor write.

**Success behaviour**  Characters and trailers match the exact version approved for publication.

**Failure behaviour**  An unpublished film shows a public unavailable page with a Home link and carries no private film details.

**Edge cases**  A character removed in a draft stays visible in the live film until the edited version is published.

**Dependencies**  Publication projection, image delivery and FR-006.

**Acceptance criteria**

- **AT-002a**  Given two named characters and a trailer in the live revision, when Stark opens, then each correct photo appears with its name and the trailer has a play action.
- **AT-002b**  Given a newer unpublished character change, when a visitor opens /stark, then the visitor sees the previous published character list.

**Related requirements**  FR-006, FR-011, FR-012, FR-017

### FR-003  YouTube gallery and outgoing links

**Priority**  High    **User roles**  Visitor    **Release**  MVP

**Source and defaults**  Owner brief. Newest-first ordering, accessible item titles and link presentation are proposed defaults.

**Description**  Show a curated YouTube gallery whose thumbnail cards open their associated YouTube content.

**Business objective**  Send interested visitors to a specific video selected by the creator.

**Entry point**  YouTube card or /youtube.

**Preconditions**  Published cards exist for a populated gallery.

**Trigger**  Open the gallery or activate a thumbnail or its title.

**Main workflow**

1. Retrieve live YouTube gallery cards in stable order.
2. Render their stored thumbnails and titles.
3. Follow the validated YouTube destination on selection.

**Alternative workflows**  Browser Back returns to the gallery. Open-in-new-tab remains available through normal browser controls.

**Business rules**  BR-04, BR-09. Use a direct outbound link without an intermediate viewing page.

**Input requirements**  Selected published card and its stored URL.

**Output requirements**  Labelled thumbnail links with a visible YouTube destination.

**Validation rules**  Allow only the YouTube video URL forms listed in §12. Resolve the canonical URL from the released record.

**Permission requirements**  Public read. Changes require admin access through FR-013.

**Data requirements**  Read live social details and image assets. A click creates no portfolio record.

**Success behaviour**  The browser hands the chosen destination to YouTube.

**Failure behaviour**  A removed provider video can fail at YouTube. The gallery remains usable on return. A failed thumbnail retains the title link.

**Edge cases**  Two distinct cards may share a destination. A hidden card disappears from the list.

**Dependencies**  Published cards, safe link generation, YouTube service after handoff.

**Acceptance criteria**

- **AT-003a**  Given two live YouTube cards, when each is selected, then its specific YouTube destination opens.
- **AT-003b**  Given a draft-only card and a withdrawn card alongside one live card, when the gallery is read anonymously, then only the live card is returned.

**Related requirements**  FR-013, FR-011

### FR-004  Instagram gallery and per-item destinations

**Priority**  High    **User roles**  Visitor    **Release**  MVP

**Source and defaults**  Owner brief and first interview answer 3. Visible provider labels are proposed.

**Description**  Show Instagram-section thumbnails. Each may open an Instagram post or Reel, or a YouTube video.

**Business objective**  Let the creator choose the best original destination for each item.

**Entry point**  Instagram card or /instagram.

**Preconditions**  Each published item holds a validated URL and selected destination platform.

**Trigger**  Open the gallery and select an item.

**Main workflow**

1. Read published cards belonging to the Instagram section.
2. Render each thumbnail, accessible title and destination platform.
3. Open that item’s validated link.

**Alternative workflows**  Keyboard activation follows the same destination as a pointer selection.

**Business rules**  BR-04, BR-09. Gallery membership and destination platform are independent for Instagram.

**Input requirements**  A selected card with Instagram or YouTube as its destination.

**Output requirements**  Gallery card and an accurate “Open on Instagram” or “Open on YouTube” action.

**Validation rules**  Destination host and supported content path must match the selected platform before release.

**Permission requirements**  Public reads the released item. Only the admin can change its destination.

**Data requirements**  Section comes from the record type. Destination and URL come from its live revision.

**Success behaviour**  The selected service opens. A YouTube destination does not move the card to the YouTube gallery.

**Failure behaviour**  If the provider rejects or removes the post, Back returns to the site. Missing images preserve the link label.

**Edge cases**  The admin may change the provider in a later revision. The current live link persists until publication.

**Dependencies**  Published social-card data, URL validation and the selected provider.

**Acceptance criteria**

- **AT-004a**  Given two Instagram cards targeting different platforms, when each is opened, then one resolves to Instagram and the other to YouTube.
- **AT-004b**  Given a draft destination change, when the public gallery is opened before and after publication, then the link switches only after publication.

**Related requirements**  FR-013, FR-011

### FR-005  Edits gallery and mixed-media projects

**Priority**  Critical    **User roles**  Visitor    **Release**  MVP

**Source and defaults**  Owner brief and first interview answer 5. Stable project URLs and gallery covers are proposed defaults.

**Description**  Present any edit made by the admin as a project with one shared description and ordered images, videos or both.

**Business objective**  Let visitors understand the entire piece of work before making an enquiry.

**Entry point**  Edits card, /edits or a direct project URL.

**Preconditions**  A project has a published revision.

**Trigger**  Open the list or select a project.

**Main workflow**

1. Read released projects and render title and cover.
2. Resolve the selected released project by permanent identifier.
3. Display the description once, render its media in order, and offer the project enquiry action when configured.

**Alternative workflows**  Image-only and video-only projects are supported. A video-only project uses a local graphic as the gallery cover.

**Business rules**  BR-05, BR-06, BR-09. A client association is optional and is never required in the data model.

**Input requirements**  Project ID or visitor choice from the list.

**Output requirements**  One detail page per project, a shared description, images with alternatives and labelled video controls.

**Validation rules**  A published project needs a title, one description and at least one valid media entry.

**Permission requirements**  Public reads live projects only. Draft previews use a separate authenticated view.

**Data requirements**  Fetch a consistent project revision and its ordered entries. The first ready image is the proposed cover.

**Success behaviour**  A personal project and a commissioned one have the same browsing and enquiry behaviour.

**Failure behaviour**  An unknown or withdrawn project returns a public unavailable page with a route back to Edits.

**Edge cases**  A changed title preserves its project URL. One unavailable video leaves the description and remaining media usable.

**Dependencies**  Publication, protected image delivery, embedded player, WhatsApp contact setting.

**Acceptance criteria**

- **AT-005a**  Given a personal project with one image and one video, when its link opens, then both appear in saved order under one shared description.
- **AT-005b**  Given a video-only project, when the list and detail open, then the project can be selected and played without uploading a cover image.

**Related requirements**  FR-006, FR-007, FR-014

### FR-006  Embedded trailers and edit videos

**Priority**  Critical    **User roles**  Visitor, admin    **Release**  MVP

**Source and defaults**  First interview answer 6. Click-to-load, original links and the failure presentation are proposed defaults.

**Description**  Play supported YouTube videos and eligible Instagram videos or Reels inside the film or project page.

**Business objective**  Let a viewer watch in context while retaining a route to the creator’s original post.

**Entry point**  A trailer or project video in public content or authenticated preview.

**Preconditions**  Admin supplied a supported video link. Actual playback depends on the provider and viewer conditions.

**Trigger**  Visitor selects Play or Load video.

**Main workflow**

1. Show a local labelled placeholder and original-platform link.
2. On activation, create the official provider player or embed for the validated URL.
3. Give the player accessible identification and retain the original link beside it.

**Alternative workflows**  A visitor can use the original link without loading the player. If the provider requires a further Play tap, its own controls handle it.

**Business rules**  BR-06, BR-12. Initial render contacts no video provider. Raw uploaded video and arbitrary embed HTML are outside the workflow.

**Input requirements**  Video label, YouTube or Instagram provider, canonical video URL.

**Output requirements**  In-page player, accessible “Open on [platform]” link, local status for detectable load failures.

**Validation rules**  Accept supported page URLs, reject Stories, profile URLs and arbitrary iframe markup for playback. Provider availability can change later.

**Permission requirements**  Public receives references only from live revisions. Private previews require an admin session.

**Data requirements**  Store validated links and labels, with no copy of the external video. View counts or viewer IDs are unnecessary.

**Success behaviour**  With an eligible source, the viewer can start playback while staying on the page.

**Failure behaviour**  On detectable load failure offer Retry and the original link. Keep the original link visible even if a cross-origin player hides its error state.

**Edge cases**  Deleted, private, age-limited or region-restricted media can also fail at the original source. Multiple players load independently.

**Dependencies**  Official YouTube/Instagram embeds and provider access policies in §12.

**Acceptance criteria**

- **AT-006a**  Given separate eligible YouTube and Instagram fixtures, when the viewer activates each, then its official player renders in the page and can be played under supported conditions.
- **AT-006b**  Given a blocked embed, when it fails or shows a provider error, then the original link and other page content remain accessible.

**Related requirements**  FR-002, FR-005, FR-012, FR-014

### FR-007  WhatsApp enquiries

**Priority**  High    **User roles**  Visitor    **Release**  MVP

**Source and defaults**  First interview answer 1. General and project-specific buttons, draft wording and placement are proposed defaults.

**Description**  Open a WhatsApp conversation with the business through a general contact action or an edit-specific enquiry.

**Business objective**  Help the visitor start a relevant conversation with minimal typing.

**Entry point**  Home Contact area or “Enquire about this edit” on a released project.

**Preconditions**  A valid public-facing business contact number has been published.

**Trigger**  Visitor selects the enquiry action.

**Main workflow**

1. Read the released contact setting and, for a project, its released title.
2. Build the official click-to-chat handoff with encoded draft text.
3. Open WhatsApp or WhatsApp Web. The visitor can edit, send or close the message there.

**Alternative workflows**  The general message names Ashmith Creations without referencing any project. Back returns to the originating page.

**Business rules**  BR-07, BR-12. The site does not send messages or record their content, delivery or completion.

**Input requirements**  Configured number, action context and optional public project title. No visitor-entered contact details.

**Output requirements**  An accessible WhatsApp action. Proposed project wording is “Hi Ashmith Creations, I’m interested in [project title].”

**Validation rules**  Normalize the business number in international format, encode draft text and use the official service host.

**Permission requirements**  Public can open contact. Only the admin can alter the destination through the settings workflow.

**Data requirements**  Read settings and released title. The website creates no enquiry or message record.

**Success behaviour**  Correct recipient and editable draft open. The visitor controls sending.

**Failure behaviour**  Missing destination shows “Enquiries are currently unavailable.” If WhatsApp is inaccessible, the portfolio remains navigable.

**Edge cases**  A title with punctuation or non-Latin characters is encoded once. Cancelling after the handoff has no site-side effects.

**Dependencies**  Active owner-supplied WhatsApp business contact, WhatsApp click-to-chat and live site settings.

**Acceptance criteria**

- **AT-007a**  Given a published project title containing an ampersand, when enquiry is selected, then the editable draft contains the exact title and correct business recipient.
- **AT-007b**  Given an unavailable contact setting or a cancelled handoff, when the visitor returns, then no enquiry is created and the project remains accessible.

**Related requirements**  FR-005, FR-016

### FR-008  Admin sign-in, session and sign-out

**Priority**  Critical    **User roles**  Admin    **Release**  MVP

**Source and defaults**  First interview answer 2 and decision 3B. One preprovisioned admin and session limits are proposed operating defaults.

**Description**  The active admin signs in with email and password to reach protected tools.

**Business objective**  Restrict editorial and contact-setting changes to the site’s administrator.

**Entry point**  /admin or /admin/login.

**Preconditions**  The owner-admin account was provisioned privately and remains active.

**Trigger**  Submit credentials, return with a session, or select Sign out.

**Main workflow**

1. Validate the email/password form and rate limits.
2. Verify the stored password hash and account state.
3. Rotate the session identifier, issue a protected session and show the dashboard.
4. Sign out revokes that session server-side and returns to sign-in.

**Alternative workflows**  An existing valid session opens the dashboard. Expiry returns the admin to sign-in with a local return path.

**Business rules**  BR-08, BR-12. Public browsing and private authentication are separate.

**Input requirements**  Admin email and password. Login and logout accept protected requests over HTTPS.

**Output requirements**  Protected session and dashboard, or generic failure/expiry feedback.

**Validation rules**  Normalize email, compare credentials safely, enforce configured throttling and reject external return destinations.

**Permission requirements**  Enabled admin identity for entry. Check role and session again on every private operation.

**Data requirements**  Read E-01, create/revoke E-02, record redacted authentication events.

**Success behaviour**  A valid admin reaches editing controls. Logging out prevents further access with that session.

**Failure behaviour**  Invalid, unknown or disabled credentials give the same public-facing failure. A throttled request has retry guidance.

**Edge cases**  A stale tab tries to save after logout. Reject the write and retain the last saved private revision.

**Dependencies**  Secure credentials bootstrap, session storage, HTTPS and clock.

**Acceptance criteria**

- **AT-008a**  Given the active admin’s credentials, when signing in and then out, then dashboard access succeeds before logout and fails afterward using the previous session.
- **AT-008b**  Given anonymous, expired or disabled access, when a private write is requested, then no content change occurs.

**Related requirements**  FR-009, FR-010

### FR-009  Password recovery by email

**Priority**  Critical    **User roles**  Admin    **Release**  MVP

**Source and defaults**  Owner decision 3B. Generic response, expiry and one-time tokens are derived security controls.

**Description**  Return control to the registered mailbox holder through a time-limited password-reset link.

**Business objective**  Recover access to the portfolio without allowing public registration or disclosing the admin address.

**Entry point**  Forgot password on sign-in, then the reset link in the email.

**Preconditions**  An active account has a verified mailbox and the transactional sender is configured.

**Trigger**  Submit an email or submit a replacement password using an issued token.

**Main workflow**

1. Accept a rate-limited recovery request with uniform feedback.
2. For an eligible account, prepare a random token, store its digest and enqueue a private email.
3. On valid submission atomically change the password hash, consume all outstanding reset tokens and revoke existing sessions.
4. Return the admin to sign-in.

**Alternative workflows**  The admin can cancel, request a new link after expiry or ignore an unsolicited email.

**Business rules**  BR-08, BR-12. Opening the reset page alone has no credential-changing effect.

**Input requirements**  Email, valid reset token and a replacement password that meets the configured policy.

**Output requirements**  Generic request receipt, private reset email and completion or expiry feedback.

**Validation rules**  Single-use token, trusted reset origin, configured expiry and password validation. Concurrent redemptions allow one success.

**Permission requirements**  Request is public. Only possession of a valid token for the enabled account authorizes completion.

**Data requirements**  Store token digest and expiry, login state and a redacted audit outcome. Secrets are excluded from logs.

**Success behaviour**  The new credentials work, previous password and sessions cease working, and redemption cannot be repeated.

**Failure behaviour**  Unknown email gets the same receipt. Mail failure triggers bounded retries. An invalid/expired link offers a new request.

**Edge cases**  Multiple email requests can coexist until a reset succeeds. Opening a link in a mail scanner cannot consume it.

**Dependencies**  Verified owner mailbox, email delivery and secure token generation. See §§15 and 16.

**Acceptance criteria**

- **AT-009a**  Given a valid link, when a new password is submitted, then exactly one reset succeeds and all earlier sessions and reset links are invalid.
- **AT-009b**  Given an unknown email or expired token, when recovery is attempted, then the site reveals no account identity and credentials stay unchanged.

**Related requirements**  FR-008

### FR-010  Admin dashboard, draft saving and preview

**Priority**  Critical    **User roles**  Admin    **Release**  MVP

**Source and defaults**  Owner decision 2A. Status filters, save warnings and stale-edit detection are proposed defaults.

**Description**  Let the admin find records, edit a private working copy and preview the version that could be published.

**Business objective**  Let the owner inspect changes before any visitor sees them.

**Entry point**  Dashboard, content list or editor after sign-in.

**Preconditions**  Active admin session and a record type supported in the current release.

**Trigger**  Choose an item, Save draft, Preview, or leave an editor.

**Main workflow**

1. List records by section and state.
2. Load a working revision and its version.
3. Validate entered fields, save the working copy and advance the version atomically.
4. Render the saved revision in an authenticated preview using the public layout.

**Alternative workflows**  Drafts may omit publish-required fields. Preview labels missing fields. Unsaved edits prompt Save draft, Discard changes or Stay before an in-app exit.

**Business rules**  BR-01, BR-08, BR-10. Preview and draft saves never change the public pointer.

**Input requirements**  Typed editorial fields, record type, working version and authenticated admin session.

**Output requirements**  State, pending-change indicator, saved feedback, version and admin-only preview.

**Validation rules**  Reject malformed supplied fields. Enforce server-side version precondition and publish-specific validation separately.

**Permission requirements**  Only the active admin reads drafts or previews. Use private, non-indexable, non-shared-cache responses.

**Data requirements**  Create an immutable working snapshot and update the edit pointer in one commit. Preserve the live revision.

**Success behaviour**  Reload reopens the saved draft. Public and private views can intentionally differ.

**Failure behaviour**  Conflict leaves both saved data and live revision intact. Offer reload and manual reapplication of unsaved changes.

**Edge cases**  Expiry, duplicate save or interrupted connection must never silently publish changes. Unsaved local work can be lost on browser termination.

**Dependencies**  FR-008, content repository and revision-aware editors.

**Acceptance criteria**

- **AT-010a**  Given a live item and a saved draft edit, when the admin previews it and a visitor opens its public page, then only the admin sees the edit.
- **AT-010b**  Given two tabs with the same starting version, when the second saves after the first, then it receives a conflict and cannot overwrite the first save.

**Related requirements**  FR-008, FR-011, FR-012, FR-013, FR-014, FR-016

### FR-011  Publish, unpublish and restore

**Priority**  Critical    **User roles**  Admin    **Release**  MVP

**Source and defaults**  Owner decision 2A. Restoring the last published version and atomic version checks are proposed defaults.

**Description**  Make an explicit working revision public, withdraw it, or restore its last released version.

**Business objective**  Keep publication predictable and make a mistaken withdrawal reversible.

**Entry point**  Editor, preview or dashboard record actions.

**Preconditions**  Active admin, correct state, current version, and complete content for the chosen public revision.

**Trigger**  Confirm Publish, Unpublish or Restore.

**Main workflow**

1. Recheck authorization, state and version.
2. Validate the selected snapshot and all its media references.
3. Atomically update visibility pointers and record an audit event.
4. Make the public route, index and controlled asset reads agree before acknowledging success.

**Alternative workflows**  Cancel makes no change. The admin can publish a newer working draft explicitly from Hidden or restore its prior release.

**Business rules**  BR-01, BR-10, BR-11. Restore selects the last published snapshot, even if a newer private draft exists.

**Input requirements**  Record ID, intended action, target revision where relevant, expected version and retry identifier.

**Output requirements**  New visibility state, public-version identifier and clear action feedback.

**Validation rules**  Reject stale versions, illegal transitions, missing required fields and unusable local image references.

**Permission requirements**  Only an active admin can transition content, including site settings.

**Data requirements**  Maintain working, live and last-published pointers, stable first-publication time, version and audit event.

**Success behaviour**  Fresh public reads reflect the committed state. Hidden items are removed from listings, deep links and assets with no remaining live reference.

**Failure behaviour**  Validation or transition failure leaves the previous public state intact. A lost response is resolved by querying status or replaying the same request.

**Edge cases**  A shared image remains visible while another live item references it. Restore rechecks assets and never exposes a newer private draft.

**Dependencies**  Transactional storage, coherent public reads, media reference checks and audit persistence.

**Acceptance criteria**

- **AT-011a**  Given a live project with a newer draft, when it is unpublished and restored, then it disappears and returns at its stable URL with the last released content.
- **AT-011b**  Given an incomplete draft or stale version, when Publish is attempted, then errors identify the problem and the previous public revision remains available.

**Related requirements**  FR-010, FR-015, FR-016

### FR-012  Maintain Stark, trailers and characters

**Priority**  Critical    **User roles**  Admin    **Release**  MVP

**Source and defaults**  Owner brief, first interview answers 4 and 6, and decision 1B. Optional poster and ordering controls are proposed.

**Description**  Edit the fixed film’s information, trailer links and character names with photographs.

**Business objective**  Keep the film presentation current without development work.

**Entry point**  Dashboard → Stark editor.

**Preconditions**  The system has provisioned one fixed film record. The admin is signed in.

**Trigger**  Change film data or add, reorder, replace or remove a character or trailer.

**Main workflow**

1. Open the current working film snapshot.
2. Update the synopsis and optional poster, ordered character/photo pairs or named video links.
3. Save and preview the complete film together.
4. Explicit publication replaces the live film snapshot.

**Alternative workflows**  Cancel row edits before save. Remove one character from a draft without affecting its previous public appearance.

**Business rules**  BR-03, BR-06, BR-10. The MVP film anchor and /stark identity are fixed.

**Input requirements**  Film display title and synopsis, optional poster and alternative text, named character/photo rows, labelled supported trailer links.

**Output requirements**  Ordered editable groups, validation guidance and a faithful film preview.

**Validation rules**  Publish requires title and synopsis. Every present character has a name, ready photo and text alternative. Every present trailer needs a label and supported URL.

**Permission requirements**  Only the active admin edits the film. MVP never authorizes creation of another film.

**Data requirements**  Store film, character and trailer data on the same revision. Preserve their order.

**Success behaviour**  After publication, edits and order appear together on Stark.

**Failure behaviour**  A missing photo or invalid URL on a populated row prevents publication and identifies the affected row.

**Edge cases**  Empty groups are permitted with the display rules in FR-002. Duplicate character names remain distinct via local row IDs.

**Dependencies**  FR-006, FR-010, FR-011, FR-015 and the preprovisioned Stark record.

**Acceptance criteria**

- **AT-012a**  Given two characters, when the admin swaps their order and replaces one photo then publishes, then the public film shows the correct order and pairing.
- **AT-012b**  Given the MVP installation, when the admin looks for film creation or requests it directly, then a second film cannot be created.

**Related requirements**  FR-002, FR-006, FR-010, FR-011, FR-015

### FR-013  Maintain the two social galleries

**Priority**  High    **User roles**  Admin    **Release**  MVP

**Source and defaults**  Owner brief and first interview answer 3. Manual thumbnail upload, accessible titles and stable sorting are proposed defaults.

**Description**  Create and revise thumbnail-link pairs separately for the YouTube and Instagram sections.

**Business objective**  Let the owner select social content and exactly where each card sends a visitor.

**Entry point**  Dashboard → YouTube or Instagram → New item or Edit.

**Preconditions**  Active admin and a known gallery section.

**Trigger**  Enter a new card or modify its thumbnail, title or destination.

**Main workflow**

1. Bind the record to the chosen section.
2. Enter its title, attach a thumbnail and set the platform and URL.
3. Save the draft, preview the labelled link, and publish after validation.

**Alternative workflows**  Withdraw a card through FR-011. To cross-list content, create a distinct card in the other section.

**Business rules**  BR-04, BR-09. YouTube cards target YouTube. Instagram cards target Instagram or YouTube per item.

**Input requirements**  Section, title, ready thumbnail, text alternative, selected provider and destination URL.

**Output requirements**  Private card preview and, after publication, the corresponding public gallery entry.

**Validation rules**  Check provider/URL agreement and required fields on publish. The gallery section cannot change in place.

**Permission requirements**  Active admin. The server verifies the record’s section on every write.

**Data requirements**  One social item per stable record with independent revision and unpublish state.

**Success behaviour**  The right gallery displays the published thumbnail and correctly labelled destination.

**Failure behaviour**  An invalid host, missing image or mismatched provider is identified on the form and blocks release.

**Edge cases**  A deliberate duplicate destination is allowed. Repeated submission with the same request identifier creates one item.

**Dependencies**  Validated URLs, ready images and editorial workflow.

**Acceptance criteria**

- **AT-013a**  Given an Instagram card pointing to YouTube, when the admin publishes it, then its thumbnail appears in Instagram and opens the selected YouTube video.
- **AT-013b**  Given a YouTube-section card with an Instagram URL, when Save or Publish is attempted, then the form identifies the mismatch and no invalid link goes live.

**Related requirements**  FR-003, FR-004, FR-010, FR-011, FR-015

### FR-014  Maintain Edits projects

**Priority**  Critical    **User roles**  Admin    **Release**  MVP

**Source and defaults**  Owner brief and first interview answers 5 and 6. Ordering controls and minimum media count are proposed defaults.

**Description**  Create and edit personal or commissioned projects with a single description and an ordered collection of media.

**Business objective**  Give the admin control over how a complete edit is presented.

**Entry point**  Dashboard → Edits → New project or Edit.

**Preconditions**  Active admin and a private working copy or new-project form.

**Trigger**  Add a project, upload an image, paste a video link, reorder media or change its description.

**Main workflow**

1. Enter a project title and shared description.
2. Add image entries or labelled YouTube/Instagram video entries in order.
3. Save draft and inspect the project preview.
4. Publish when complete.

**Alternative workflows**  A single-image or single-video project uses the same form. Removing an entry from a draft keeps the live revision intact.

**Business rules**  BR-05, BR-06, BR-10. No client field or commission proof is required. Rights clearance happens outside the site.

**Input requirements**  Title, shared description and media entries. Images need a ready upload and alt text. Videos need a label and supported link.

**Output requirements**  Ordered project preview and stable public detail URL upon publication.

**Validation rules**  At least one valid media entry on publish. Trim blank titles and descriptions. Validate each populated entry.

**Permission requirements**  Only the admin can create or revise projects.

**Data requirements**  Store one descriptive project snapshot and a list of typed media entries on that revision.

**Success behaviour**  Adding several media items produces one project card and one detail page.

**Failure behaviour**  An invalid media entry blocks publication, names the row and preserves the last public project.

**Edge cases**  Removing the last media entry is allowed in a draft. A changed project title keeps its existing URL.

**Dependencies**  Image upload, URL validation, preview and publication.

**Acceptance criteria**

- **AT-014a**  Given an admin’s personal edit, when an image and a video are published together, then one project contains both and displays its description once.
- **AT-014b**  Given a live project, when all media are removed from its draft and publication is attempted, then release fails and the live project remains intact.

**Related requirements**  FR-005, FR-006, FR-010, FR-011, FR-015

### FR-015  Image upload and controlled delivery

**Priority**  High    **User roles**  Admin, visitor    **Release**  MVP

**Source and defaults**  Brief requires manageable photographs and thumbnails. Direct uploads, accepted formats and limits are proposed engineering defaults.

**Description**  Accept images for film, characters, cards and projects, and serve public images only while a live revision references them.

**Business objective**  Give the owner a reliable image workflow while keeping unfinished or withdrawn material private.

**Entry point**  Image chooser in a content or settings editor. Delivery through a referenced image URL.

**Preconditions**  An active admin session for upload. Public delivery requires at least one live reference.

**Trigger**  Select a local image or request its published display version.

**Main workflow**

1. Check authorization and configured byte/pixel limits.
2. Decode and validate a permitted format, strip metadata and generate safe display versions.
3. Return a ready asset reference to the editor.
4. Verify current public references or an authorized private preview before serving.

**Alternative workflows**  Retry a failed upload or replace a selected image in a draft. A shared image can remain in other published items.

**Business rules**  BR-10, BR-11. A successful upload alone grants no public access.

**Input requirements**  Image bytes in a permitted format. Context-specific alternative text is entered alongside its editorial reference.

**Output requirements**  Progress or working status, ready identifier and preview, or an actionable rejection.

**Validation rules**  Check actual decodable format and dimensions, size and content policy in S-06. Reject executable/vector uploads and raw video.

**Permission requirements**  Upload and private reads require admin. Public reads evaluate live references for every derivative.

**Data requirements**  Store a private generated object key, dimensions, type, length, state and owner. Keep original filenames and embedded camera/location metadata private.

**Success behaviour**  A ready image can be attached and appears publicly only after publication.

**Failure behaviour**  Failed validation or processing leaves no ready public asset. Retry can use a new valid file.

**Edge cases**  A timed-out upload may already have completed. Replaying its identifier resolves the prior result. Clean unreferenced uploads under the retention policy.

**Dependencies**  Private media storage, image processing, reference-aware serving and size settings.

**Acceptance criteria**

- **AT-015a**  Given an uploaded draft-only photo, when its URL is requested publicly before and after authorized publication, then access changes from unavailable to available.
- **AT-015b**  Given a file over the configured limit or with inconsistent contents, when submitted, then the editor gets an error and no publishable image is created.

**Related requirements**  FR-011, FR-012, FR-013, FR-014, FR-016

### FR-016  Site artwork, About and WhatsApp settings

**Priority**  High    **User roles**  Admin    **Release**  MVP

**Source and defaults**  Decision 5A and the WhatsApp enquiry requirement. An editable settings singleton, About anchor and specific control placement are proposed defaults.

**Description**  Edit public presentation and contact information without changing the four destinations or admin credentials.

**Business objective**  Let the owner update artwork, biography and business contact as part of ordinary publishing.

**Entry point**  Dashboard → Site settings.

**Preconditions**  An active admin and the singleton settings record.

**Trigger**  Edit a permitted field, preview it or explicitly publish it.

**Main workflow**

1. Load site settings with current version.
2. Upload replacement artwork, edit optional About copy or enter a business WhatsApp number.
3. Save and preview the changes.
4. Publish valid settings to update public contact actions and home artwork together.

**Alternative workflows**  Omit a biography or artwork to use the defined public fallbacks. Clear the number intentionally to disable enquiries.

**Business rules**  BR-02, BR-07, BR-10, BR-13. Account recovery email is separate from public contact information.

**Input requirements**  Optional cleared logo, four card images, short biography and normalized public-facing WhatsApp number.

**Output requirements**  Preview of artwork, About section and contact availability. UI states that the configured number appears in public WhatsApp links.

**Validation rules**  Check image readiness and reference type. Validate a supplied number in international format. Save text as plain text.

**Permission requirements**  Active admin only. Public response omits any private operational settings.

**Data requirements**  Versioned site payload with specific artwork references and a single contact destination.

**Success behaviour**  Publication updates all affected public actions. An unconfigured number produces one consistent unavailable state.

**Failure behaviour**  Invalid settings block release and leave the current contact and artwork live.

**Edge cases**  Withdrawing settings uses the default wordmark/card labels, omits empty About and disables enquiries until settings are restored.

**Dependencies**  Image handling, editorial workflow and owner-supplied brand/contact assets.

**Acceptance criteria**

- **AT-016a**  Given a new number saved privately, when viewing public contact before and after publication, then it switches only when published.
- **AT-016b**  Given no published biography or contact destination, when home loads, then the four cards work, empty About navigation is omitted and contact is marked unavailable.

**Related requirements**  FR-001, FR-007, FR-010, FR-011, FR-015

### FR-017  Additional film pages and film discovery

**Priority**  High    **User roles**  Admin, visitor    **Release**  Phase 2

**Source and defaults**  First interview answer 4 and explicit decision 1B. More films navigation and stable ID-based routes are proposed Phase 2 defaults.

**Description**  A later release lets the admin add independent films with their own information, trailers, characters and visibility.

**Business objective**  Grow the film portfolio while preserving all existing Stark links and the four-card home.

**Entry point**  Phase 2 admin Add film action and published film discovery from the Stark page.

**Preconditions**  The Phase 2 software update and migration are installed. Existing Stark identity, URL and content are preserved.

**Trigger**  Admin creates another film or visitor opens More films.

**Main workflow**

1. Create a separate film record and private snapshot.
2. Edit, preview and publish it with the same film validation as Stark.
3. List only released additional films under More films and open a stable detail URL for the chosen film.

**Alternative workflows**  A hidden additional film drops out of discovery. If Stark is hidden, its public unavailable screen may still offer More films when at least one additional film is live.

**Business rules**  BR-03, BR-10, BR-14. The Stark homepage card continues to open /stark.

**Input requirements**  New film title, synopsis and optional approved media governed by FR-012.

**Output requirements**  Independent film detail and a More films entry point whenever additional public films exist.

**Validation rules**  Give every film a unique immutable record identifier. Never reuse the reserved Stark key.

**Permission requirements**  Only active admin creates films after the release is enabled. Visitors read released titles only.

**Data requirements**  Reuse film/revision, character and trailer relationships with separate parents per film.

**Success behaviour**  The second film can be changed or withdrawn without altering Stark.

**Failure behaviour**  Failed migration preserves the previous release or uses a verified rollback. Invalid film drafts stay private.

**Edge cases**  Same display title on different films keeps distinct URLs. If the last additional film is withdrawn, hide the discovery entry point.

**Dependencies**  Phase 2 update, tested migration, backward-compatible public URLs and permission gates.

**Acceptance criteria**

- **AT-017a**  Given an upgraded deployment, when a second film is published, then it is discoverable independently and /stark still returns its original film.
- **AT-017b**  Given the second film is withdrawn, when its direct URL and More films are opened, then its details disappear while Stark remains available if live.

**Related requirements**  FR-002, FR-010, FR-011, FR-012

<a id="section-09"></a>

## 9. User journeys and workflows

#### Discovery, playback and enquiry

| Journey and start | User action and application response | Backend and data change | Alternatives, failure and completion |
| --- | --- | --- | --- |
| J-01 · Discover a section. First-time visitor opens home. | Choose Stark, YouTube, Instagram or Edits from the four cards. On mobile, the menu also reaches Work, About when present, and Contact. | Resolve live site settings and released section data. Public reads create no records. | Empty section gives local guidance and a return route. Retry a failed load. Journey ends inside the chosen section. A returning visitor can use the same URL directly. |
| J-02 · Watch or follow content. Visitor opens a film, project or gallery. | Select Play within film/project, or select the labelled destination in a social gallery. The former loads the official player. The latter hands off immediately. | Read only a published revision. On Play, allow the chosen provider request. No video is copied and no visitor identity is required. | Restricted embed keeps an original-platform link. Outgoing platform controls its own error. Back or closing a player leaves the rest of the page usable. |
| J-03 · Ask about an edit. Visitor arrives through a shared project link or Contact. | Read the description, browse media and choose the WhatsApp action. A project draft includes the released title. The visitor decides whether to send it. | Read public project and contact settings. The browser opens WhatsApp. No website-side message, lead or delivery status is created. | General Contact uses a general draft. Missing number shows unavailable. A cancelled handoff ends with no enquiry recorded. Completion on the website means handoff requested. |

**Returning visitors.** Stable item URLs support bookmarks and sharing. There is no registration, onboarding, password management or account-deletion workflow for public visitors. Optional provider logins belong to their platforms.

#### Admin access and recovery

| Journey and start | User action and application response | Backend and data change | Alternatives, failure and completion |
| --- | --- | --- | --- |
| J-04 · Start or end an admin session. Admin reaches /admin. | Submit credentials. On success show dashboard. Sign out ends access. | Authenticate against the enabled admin, issue a new session, and revoke on logout or credential reset. | Failure uses generic text. Expiry sends the admin back to sign-in. Last saved drafts are still private and available after sign-in. |
| J-05 · Recover access. Admin selects Forgot password. | Enter email, follow the emailed link, choose a new password and sign in again. | Issue a private, expiring reset token for an eligible account. On success rotate credentials, revoke sessions and consume all active reset tokens. | Uniform receipt for any email. On expired link, request another. Closing the form or opening a link without submitting preserves existing credentials. |

#### Publishing, removing content and growing the catalogue

| Journey and start | User action and application response | Backend and data change | Alternatives, failure and completion |
| --- | --- | --- | --- |
| J-06 · Create or revise work. Admin opens a protected editor. | Fill fields, add uploads or links, save privately, preview and select Publish. The visitor then sees the released snapshot. | Validate and save working revision with expected version. Validate complete publish candidate. Commit live pointer and audit together. | Cancel leaves published work usable. Incomplete draft can be saved. A stale tab gets a conflict. On success a fresh public read agrees with preview. |
| J-07 · Withdraw and restore. Published item has an earlier live version and possibly a newer draft. | Admin confirms Unpublish. Item disappears from lists and public details. Restore previews/identifies the last release and requires confirmation. | Clear live pointer, retain last-published and working pointers. On restore, validate and reattach the prior released revision. Re-evaluate all asset references. | Cancelling makes no change. Missing asset blocks restore and leaves item hidden. Publish the working version separately to release new edits. |
| J-08 · Add another film in Phase 2. Upgraded system contains Stark. | Admin chooses Add film, edits and publishes it. A visitor opens More films and the new detail page. | Create independent record with unique ID and its own revision tree. Query only released additional films. | MVP lacks this action. A hidden second film is omitted. Existing Stark links and the public portfolio work through the upgrade. |

#### Publication decisions in J-06

```mermaid
flowchart TD
  A["Admin previews saved revision"] --> B{"Confirm publication?"}
  B -->|Cancel| C["Keep current public version"]
  B -->|Publish| D{"Current and valid?"}
  D -->|No| E["Show field or conflict error"]
  E --> A
  D -->|Yes| F["Commit live revision and audit"]
  F --> G["Visitors see released content"]
```

Publication checks in J-06. A stale or invalid draft remains private. Only a confirmed, valid revision becomes public.

<a id="section-10"></a>

## 10. Application pages and UI/UX requirements

#### Selected visual reference

Owner-selected visual reference, discovery decision 5A. Circular AC monogram, four desktop cards and stacked mobile cards. The companion Word and PDF editions reproduce the selected owner-supplied image. The visual specification below also stands on its own.

**Desktop.** Match the first concept’s near-black background, centred circular gold AC monogram above the Ashmith Creations wordmark, restrained gold accents and four equal image-led cards. Use cyan, gold, magenta and violet accents for Stark, YouTube, Instagram and Edits respectively. Keep labels and actions legible without their colors.

**Mobile.** Preserve the same order and actions. Show the centred identity above stacked, wide image cards with persistent section labels. A keyboard-operable menu reveals the navigation. The reference’s sample subjects and artwork are illustrative. Production assets must come from the owner’s cleared collection.

**Navigation defaults.** Home and logo return to /. Work targets /#work. About targets /#about when published copy exists. Contact targets /#contact. Back works from every internal view. Admin tools use /admin. Public profile and search controls are omitted from the MVP proposal because their visitor workflows were never requested.

**Shared page contract.** A footer Privacy link opens P-17. Collections with another cursor expose a keyboard-accessible Load more action, preserving loaded items and their order. Public pages expose only live data. Each asynchronous fetch reserves space, shows progress and offers Retry on a recoverable error. Forms retain entered values on validation errors, announce feedback and focus the first invalid field. Label actions with text, keep dialogs keyboard accessible and return focus on dismissal. Page routes and breakpoints below are proposed defaults.

#### Public page inventory

All public pages below accept anonymous GET navigation. Browser back, keyboard activation and direct navigation are available. Empty, loading and error text must be distinguishable to assistive technology.

| Page, route and purpose | Components, data and actions | Inputs, validation and visible states | Responsive behaviour |
| --- | --- | --- | --- |
| P-01 · Home / | Logo, name, four cards, optional About copy and Contact. Select a section, open menu or WhatsApp. | No editable input. Validate internal targets through the route map. Loading shell → cards. Empty artwork uses wordmark/labels. Fetch failure offers Retry. No number shows unavailable contact. | Four across at wide desktop, stack at phone widths, use an intermediate grid as space permits. |
| P-02 · Stark /stark | Title, synopsis, optional poster, trailer group, named character/photo group. Play video or open original. Phase 2 can show More films. | Fixed key. Loading shell → live film. Empty group has local text. Hidden/missing film returns 404 with Home and no private content. Retry transient error. | Stack content and controls. Scale image aspect ratios and player width without cropping character names. |
| P-03 · YouTube /youtube | Thumbnail/title links, visible YouTube label, stable newest-first list. | No form. Load published cards only. Empty message when none. On success use real links. Missing thumbnail retains text. Retry unavailable list. | Tappable single-column cards on phones, multi-column gallery where it fits. |
| P-04 · Instagram /instagram | Instagram-section thumbnails with explicit Instagram or YouTube target label per card. | Validated destination from live revision. Loading → cards or empty gallery. Failed image keeps title link. Failed collection fetch offers Retry. | Same gallery behaviour as YouTube, preserving the destination label at all sizes. |
| P-05 · Edits /edits | Project cards with titles and first-image cover or local video fallback. Choose a detail page. | No form. Only live, stable project IDs. Loading → list or “No edits published yet.” Retry a failed list. | Compact grid on wide screens. Cards stack or wrap on narrow screens. |
| P-06 · Edit detail /edits/{id} | Title, shared description, ordered image/video group, contextual enquiry and Back to Edits. | ID must resolve to a live project. Loading → media and copy. Missing/hidden gives 404. Player errors stay local. Invalid contact disables enquiry. | One readable media column on phones. Keep media and button within the viewport. |

#### Admin entry and editorial pages

Admin pages require a valid session except the three entry/recovery pages. Auth forms use labelled inputs, password-manager support and keyboard submission. No public registration or social login is offered.

| Page, route and access | Components, data and actions | Inputs, validation and visible states | Responsive behaviour |
| --- | --- | --- | --- |
| P-07 · Sign-in /admin/login, public entry | Email, password, submit and Forgot password. Valid session can go to dashboard. | Empty form → submitting → dashboard. Invalid credentials give a generic error. Throttling shows retry guidance. | Single-column form, visible focus and no horizontal scrolling. |
| P-08 · Forgot password /admin/forgot, public entry | Email field and Submit, or return to sign-in. | Empty → validating → generic receipt. Same message for unrecognized mailbox. Transient error offers retry. | Single-column form, clear feedback and accessible field label. |
| P-09 · Reset /admin/reset, token holder | New password and confirmation, reset and return to sign-in. | Missing/expired/used token gives a new-request link. Enforce password policy. Submitting → complete → sign-in. No automatic login. | Wrap instructions and show errors adjacent to the fields. |
| P-10 · Dashboard /admin, admin | Section links, record status and pending changes, Settings and Sign out. | No content inputs. Loading → lists or invitations to add eligible types. Expired session returns to sign-in. Retry read failures. | Status and actions remain visible on narrow screens. |
| P-11 · Content list /admin/content/{type}, admin | Records by permitted section/state, title and status. New, Edit, Preview and eligible release actions. | Type/state allowlist. Loading → results or useful empty state. Reject unsupported types. Conditional actions handle conflicts. | Rows collapse into labelled cards, preserving all controls. |
| P-12 · Content editor /admin/content/{type}/{id} or /new, admin | Type-specific film, social or project form. Media chooser, ordered rows, save, preview, publish and state actions. | Field rules in FR-012–FR-014. Blank drafts permitted. Loading → editor → saved confirmation. Show row-level errors, stale edit, cancelled navigation and unsaved changes. | Stack fields and actions. Reordering supports accessible Up and Down controls in addition to any drag UI. |

#### Preview, settings and later film pages

| Page, route and access | Components, data and actions | Inputs, validation and visible states | Responsive behaviour |
| --- | --- | --- | --- |
| P-13 · Preview /admin/preview/{id}/{revision}, admin | Same visual output as the public template, plus a private Draft preview banner, Edit and explicit Publish. | Revision must belong to record. Loading → preview. Empty fields show editorial hints. Expired session requests login. A superseded preview cannot publish over a newer edit. | Preview has the same reflow as the public page. Keep editorial controls distinct and keyboard accessible. |
| P-14 · Site settings /admin/settings, admin | Artwork choosers, About copy, public WhatsApp number, save/preview/publish and visibility actions. | Optional inputs, validated number and image references. Empty fields use defaults. Success confirms saved or published state. Errors retain entered values. | Single-column form on phones with persistent field labels. |
| P-15 · More films /films, Phase 2 public | List of published films other than Stark with a link back to the original film. Select a film. | Loading → ordered additional titles. Empty list → “No additional films published.” Hide the entry point when empty. MVP route is unavailable. Retry a failed fetch. | One column on phones, adaptive grid at wider widths. |
| P-16 · Additional film /films/{id}, Phase 2 public | Same film presentation as P-02 with its own trailers and characters. Return to More films. | ID must resolve to a published additional film. Loading → detail. Empty groups follow P-02. Unknown/hidden returns 404. | Same film and player reflow as P-02. |
| P-17 · Privacy notice /privacy, public | Footer link on public pages. Read the approved account of storage, embeds, WhatsApp handoff and removal contact. Return to the portfolio. | Serve approved release copy with no form. Missing production copy fails the launch check. A transient failure offers Retry. | Single reading column, keyboard-accessible headings and usable links on mobile. |

**Interaction details.** Use inline error messages for invalid fields, a brief status announcement for save and an explicit confirmation for withdrawal/restoration. Dialogs name the affected item and have a Cancel action. Lists sort by original publication date descending, then by stable ID. Manual ordering is required inside films and projects. External gallery links use normal browser navigation.

**Layout acceptance defaults.** Verify at 320, 390, 768 and 1280 CSS px, at 200% zoom and with reduced motion. No essential control requires hover. A text label identifies every card and platform. Search is an uncommitted future idea. Production copy is recorded as an open input in §24.

<a id="section-11"></a>

## 11. Database and data requirements

This is a logical model. A development team may choose relational tables, documents or equivalent storage if it preserves the relationships, revision integrity and access rules. A field is required unless marked optional. IDs are opaque, timestamps are UTC, positions are ordered integers and URL fields contain validated canonical HTTPS URLs.

#### Editorial and access relationships

```mermaid
erDiagram
  RECORD ||--|{ REVISION : versions
  REVISION ||--o| FILM : holds
  REVISION ||--o| SOCIAL : holds
  REVISION ||--o| PROJECT : holds
  REVISION ||--o| SETTINGS : holds
  FILM ||--o{ CHARACTER : contains
  FILM o|--o{ MEDIA_ENTRY : trailers
  PROJECT o|--o{ MEDIA_ENTRY : includes
  CHARACTER }o--|| IMAGE_ASSET : portrait
  MEDIA_ENTRY }o--o| IMAGE_ASSET : imageSource
  SOCIAL }o--|| IMAGE_ASSET : thumbnail
  SETTINGS }o--o{ IMAGE_ASSET : artwork
  FILM }o--o| IMAGE_ASSET : poster
```

Editorial data relationships. Each revision chooses exactly one main payload. The media source rules are defined in the register.

```mermaid
erDiagram
  ADMIN ||--o{ SESSION : opens
  ADMIN ||--o{ RESET_TOKEN : requests
  ADMIN ||--o{ REVISION : authors
  RECORD ||--|{ REVISION : owns
  ADMIN o|--o{ AUDIT_EVENT : actor
  RECORD o|--o{ AUDIT_EVENT : target
```

Identity and audit relationships. Sessions and reset tokens belong to one account. System-generated events may omit the human actor.

A record owns many immutable revisions and may point to one live revision. Private payloads and public views are projections of the same content. The two diagrams split editorial and access relationships for readability. The field register defines optional links, uniqueness, media references and ownership.

#### Entity register — Identity and editorial records

| Entity, purpose and fields | Uniqueness and relationships | Ownership, access, lifecycle and deletion |
| --- | --- | --- |
| E-01 · AdminAccount. id, normalizedEmail, passwordHash, enabled boolean, credentialVersion integer, createdAt. | Unique id and normalizedEmail. Parent of sessions, reset tokens and authored revisions. | Owner-controlled. Access limited to authentication/authorized operations. Disable revokes sessions. Preserve audit attribution across a verified handover. |
| E-02 · AdminSession. tokenDigest, adminId, issuedAt, lastSeenAt, expiresAt, revokedAt optional, credentialVersion. | Unique token digest. One account has many sessions. Server checks enabled state and current credentialVersion. | Private. Created on login, revoked on logout, expiry or reset. Purge expired entries under retention settings. |
| E-03 · ResetToken. digest, adminId, issuedAt, expiresAt, consumedAt optional. | Digest unique. Account may have multiple outstanding tokens. On successful reset invalidate all for that account. | Private credential recovery data. Store the digest. Expired/consumed rows are eligible for prompt cleanup. |
| E-04 · ContentRecord. id, kind, reservedKey optional, workRevId, liveRevId optional, lastPublishedRevId optional, firstPublishedAt optional, lockVersion. | Unique id. Reserved keys for Stark and site settings are each unique. Every pointer targets a revision belonging to this same record. Kind is fixed. | Site-owned. Public reads require a live pointer. Hide clears live pointer. Keep work and most recent published snapshot for restore. No ordinary hard-delete control. |
| E-05 · ContentRevision. id, recordId, revisionNumber, createdBy, createdAt, typed payload and ordered child references. | Unique (recordId, revisionNumber). Exactly one compatible main payload from E-06, E-09, E-10 or E-11. Child rows reference this specific revision. | Site-owned. Immutable after save. Public reads include only the current live revision. Protect working, live and last-published versions from cleanup. |
| E-06 · FilmDetails. revisionId, title, synopsis, posterAssetId optional, posterAlt when meaningful. | One per film revision. Has zero or more character rows and ordered video-only trailer rows. Fixed record in MVP, many independently versioned records in Phase 2. | Inherits revision visibility. Delete child snapshot only when its owning revision is eligible for removal. |

**Draft completeness.** A draft may omit fields required at publish time. Required editorial fields in the remaining register apply to published snapshots. Storage invariants such as valid references, field types and revision ownership apply on every write.

#### Entity register — Media, galleries and administration

| Entity, purpose and fields | Uniqueness and relationships | Ownership, access, lifecycle and deletion |
| --- | --- | --- |
| E-07 · Character. revisionId, localId, position, characterName, photoAssetId, photoAlt. | Unique (revisionId, localId) and (revisionId, position). Belongs to one film snapshot and references E-12. Same name can occur twice. | Film owner curates rights-cleared photos. Public only through the live film. A row removed in a draft does not alter old revisions. |
| E-08 · MediaEntry. revisionId, localId, position, kind image/video, assetId and alt for image, or provider, canonicalUrl and label for video. | Unique local ID and position per revision. Exactly one source type per entry. Film entries are video trailers. Projects accept either kind. | Revision-owned. Image bytes are referenced. External videos remain with their provider. Entry removal is versioned. |
| E-09 · SocialDetails. revisionId, displayTitle, thumbnailAssetId, thumbnailAlt, destinationPlatform, canonicalUrl. | One per YouTube/Instagram social revision. Section is fixed by E-04. Destination URLs may repeat across records. | Site-owned, live projection is public. Removing a card withdraws its record, preserving restore data. |
| E-10 · EditDetails. revisionId, title, sharedDescription. | One per project revision. One or more E-08 rows required at publication. URL is derived from stable record ID. | Site-owned editorial record. Rights to a client asset remain separately governed. No client database or compulsory client field. |
| E-11 · SiteDetails. revisionId, aboutText optional, logoAssetId optional, cardAssetIds keyed by four section keys optional, publicWhatsappNumber optional. | One payload per settings revision. Bound to the unique settings record. Each artwork reference points to E-12. | Admin-only draft, live copy public. Hiding settings reverts to documented home/contact fallbacks. Recovery email lives outside this record. |
| E-12 · ImageAsset. id, generatedStorageKey, verifiedMime, byteSize, width, height, createdBy, createdAt, state pending/ready/failed. | Unique ID and storage key. May be referenced by many editorial snapshots. Track display variants under the same asset. | Site-controlled storage. Public only through a live reference. Delete bytes and variants only after retention/reference checks or verified rights-removal procedure. |
| E-13 · AuditEvent. id, timestamp, actorId optional for system, action, outcome, targetId optional, correlationId. | Unique ID. One committed release transition per operation key. Audit target may use a historical opaque ID. | Restricted operational access. Append-only within retention. Store safe metadata, redact credentials and message content, expire by policy. |

#### Operational entity register

| Entity, purpose and fields | Uniqueness and relationships | Ownership, access, lifecycle and deletion |
| --- | --- | --- |
| E-14 · OperationReceipt. scope, operationKey, payloadFingerprint, stableTargetId optional, resultState, responseReference optional, acceptedAt. | Unique (scope, operationKey). Bind scope to site, actor and operation. Save with the successful mutation. Retain uniqueness for a create operation for the target’s lifetime. | Internal only. Proposed cached replay result lasts 24 hours. Later retry with an expired result requires status reconciliation. Never silently repeat creation. Avoid retaining raw private payloads. |
| E-15 · RemovalMarker. id, scope, opaque target/asset ID, action withdraw/erase/revoke, effectiveAt, supersededAt optional. | Reconciles public visibility, verified permanent removals and account revocations across restoration. Purpose is an operational capability. An independent protected log is one implementation. | Authorized operations only. Contains no removed content. Keep applicable markers until every affected backup has expired. For withdrawal and later restoration apply the latest authorized action. |
| E-16 · RecoveryMailJob. jobId, resetReference, protectedDeliveryEnvelope, attemptCount, expiresAt, state queued/sent/failed. | Unique job per logical eligible request. Issue token and queue mail consistently. Use bounded delivery and deduplication. | Restricted mail processor. Retain the secret link only in a short-lived protected delivery envelope. Never log it. Remove the envelope after delivery or expiry. Persist only minimal delivery status per retention policy. |

```mermaid
erDiagram
  ADMIN o|--o{ OPERATION_RECEIPT : actor
  RECORD o|--o{ OPERATION_RECEIPT : target
  RECORD o|--o{ REMOVAL_MARKER : target
  IMAGE_ASSET o|--o{ REMOVAL_MARKER : target
  ADMIN o|--o{ REMOVAL_MARKER : target
  RESET_TOKEN ||--o| RECOVERY_MAIL_JOB : delivery
```

Operational records. Receipts protect retries, removal markers survive recovery, and each eligible reset request has one delivery job.

**Operational consistency.** During restore, apply later withdrawal/restoration decisions and credential revocations up to the recovery point plus available subsequent removal markers. When that evidence is incomplete, keep the recovered site private until the owner verifies visibility and admin access. Restoration must not re-expose a known withdrawn item.

#### Integrity, ordering and atomic changes

| Invariant | Engineering requirement | Verification |
| --- | --- | --- |
| Revision boundary | Read the public item, payload and children as one consistent live snapshot. A crossed record/revision link must be rejected on writes. | AT-002, AT-010 and VT-01 |
| Typed references | Image entries reference ready assets at publication. Video entries carry one supported platform and URL. Social section and selected destination agree. | AT-006, AT-013, AT-015 |
| Concurrency | Use a revision/version precondition for modifying an existing record. Return the current version on conflict only to the authenticated admin. | AT-010 and VT-03 |
| Atomic release | Publication pointer changes, first-publication time and release audit commit together. Use coherent versioned reads or invalidate app-controlled caches before success. | AT-011 and VT-01 |
| Recovery and retries | A write retried with the same operation key and same payload returns the original result. A reused key with different input fails. Store the result durably for the defined replay window. | VT-03 |
| Order | Public collections sort by first publication descending, with stable ID ascending for ties. Republishing or restoration keeps original first-publication time. Children use explicit position. | AT-003, AT-005, AT-012 |
| Hidden media | Final public reference removal closes fresh requests for all site-controlled derivatives. Keep draft references private. Copies previously downloaded by visitors are outside site control. | AT-011, AT-015 and VT-01 |
| Lifecycle | Keep revisions needed for current working, public and restore pointers. Reclaim abandoned uploads only after checking all retained references. Restore test data must include database and media together. | VT-06 |

**Sensitive data boundary.** Store the admin email and hashed credentials privately. The configured business WhatsApp number is necessarily present in public enquiry links. Keep enquiry text inside the WhatsApp handoff. No visitor identity, chat transcript, external provider password or permission evidence record is part of the model.

<a id="section-12"></a>

## 12. API and integration requirements

These are logical capabilities, with proposed HTTP methods. An implementation can use server-rendered routes or equivalent operations. No provider credentials or final internal endpoint contract is assumed. API identifiers distinguish capabilities from page routes.

**Common contracts.** Public GETs return released display fields. Private operations verify session, admin role and site. Protect cookie-based writes against CSRF. Return safe field errors. Proposed status codes are 400/422 invalid, 401 unauthenticated, 403 forbidden, 404 absent/hidden, 409 conflict, 413 oversized, 429 throttled and 503 temporarily unavailable.

**Rate and replay defaults.** GET is repeatable. Throttle reads, auth and uploads with retry guidance. Bind editorial write keys to actor, operation and payload. Check expected version on updates. E-14 defines replay and reconciliation after the proposed 24-hour response window.

#### Public and authentication operations

| API and proposed method | Request and response | Authentication, validation and failure | Replay and limits |
| --- | --- | --- | --- |
| API-01 · Home/site GET | Public settings, four routes and contact availability. | Public. Select singleton live settings and safe defaults. Transient read failure can retry. | Safe GET, public read quota. |
| API-02 · Section list GET | Type + optional opaque cursor → live summaries, order, next cursor when present. Includes additional films only in Phase 2. | Public. Validate enum and cursor. Return empty list or 400 for invalid input. | Safe GET, bounded results. Proposed 24 per page, Load more preserves order. |
| API-03 · Detail GET | Stark key or project/Phase 2 film ID → current public revision, children and public links. | Public. Validate record kind, identity and live pointer. Unknown/hidden → 404. | Safe GET, public read quota. |
| API-04 · Display asset GET | Display asset/variant ID → image response or unavailable. | Public only for currently live references. Authorized preview may access a private ready asset. Others → 404. | Safe GET. Prevent stale access through shared caches. |
| API-05 · Sign-in POST | Email, password, optional internal return path → session and dashboard target. | Public entry. Verify credentials and enabled state. Generic denial or 429. | Attempts counted. Fresh valid login rotates session. Backoff on repeated failures. |
| API-06 · Sign-out POST | Current session and CSRF proof → signed-out state. | Revoke presented active session. Repeated logout safely returns signed-out state. | Idempotent end state, bounded request rate. |
| API-07 · Request reset POST | Email → uniform receipt. For eligible account enqueue private mail. | Public and throttled. Check input format. Unknown/disabled address receives same receipt as eligible address. | Deduplicate client retries and mail jobs. Limit per mailbox and origin. |
| API-08 · Complete reset POST | Valid token, new password and confirmation → sign-in route. | Token authorizes reset only. Verify expiry, enabled account and policy. Invalid token gives recovery path. | Single successful redemption. Never retry submitting a secret automatically. |

#### Editorial and utility operations

| API and proposed method | Request and response | Authorization, validation and failure | Replay and limits |
| --- | --- | --- | --- |
| API-09 · Inventory GET | Type/status or record ID → private list or editable current version. | Active admin. Validate filter, type and record. 401/403/404 as applicable. | Safe GET, bounded private pages. |
| API-10 · Create draft POST | Allowed record type, fields, operation key → new record ID, work revision and version. | Active admin. MVP permits social cards/projects. Additional film only in Phase 2. System provisions singleton records. | Same key and payload → same record. Enforce size and rate limits. |
| API-11 · Save draft PUT | ID, typed snapshot, expected version and operation key → new work revision/version. Includes settings. | Active admin. Validate supplied fields, safe URLs, references and revision ownership. Invalid → field errors, stale → 409. | Conditional write. Retry same key before creating another revision. |
| API-12 · Preview GET | Record and revision IDs → private preview projection. | Active admin. Revision must match record. 404 if absent. Do not publicly cache any response. | Safe GET, bounded preview requests. |
| API-13 · Publish POST | ID, working revision, expected version, key → live revision/state. | Active admin. Candidate must equal current work pointer and pass complete validation. 409 or 422 on failure. | Idempotent keyed transition and one audit event. |
| API-14 · Unpublish POST | ID, expected version, key → Hidden and retained last release. | Active admin. Only from Live. Hide projections/assets coherently. 409 for conflicting transition. | Keyed replay returns original result. |
| API-15 · Restore POST | ID, expected version, key → Live with last published revision. | Active admin. Only from Hidden. Validate retained references before restoring. | Keyed replay. Invalid candidate remains hidden. |
| API-16 · Upload image POST | File and key → ready asset ID/metadata or pending operation reference. | Active admin. Enforce byte, dimension and format limits. Reject invalid or failed files. | Retry by key. Throttle bytes and request count. No public originals. |
| API-17 · Upload status GET | Operation or asset ID → pending/ready/failed and safe reason. | Active admin, site-scoped. Unknown/private references denied appropriately. | Safe GET with bounded polling and backoff. |

Reading/constructing outbound links, including WhatsApp, needs no visitor-submitted POST and no messages API. Analytics, if later approved, must use the minimal event contract in §17.

**URL acceptance defaults.** Accept canonical HTTPS YouTube watch, Shorts and youtu.be video links. Normalize permitted mobile/www host variants and remove extraneous tracking parameters. Instagram outgoing cards may use /p/ and /reel/ post links. For Instagram playback use eligible video/Reel links, including a video post where the provider supports it. Validate the host and content path with a URL parser. Reject profiles, Stories, unresolvable share-only shortcuts, raw embed HTML, unrelated hosts and mismatched platform choices. For an ambiguous /p/ URL show a preview and require the admin to verify it is a video. A provider outage is a playback issue, separate from malformed input.

#### Integration and dependency contracts

| Integration | Data, authentication and trigger | Failure, retry, timeout and ownership |
| --- | --- | --- |
| YouTube official embedded player and outbound links | Pass only the validated video identifier/URL upon Play, or follow an ordinary gallery link. Public embeds require no admin-supplied YouTube login. Respect provider identification/referrer requirements. | The owner can disable embedding or the video may be restricted. Always expose the original link. Apply the proposed 10-second local load indication threshold and offer manual Retry for detectable failures. YouTube controls final playback. |
| Instagram official embeds and outbound links | Use an official embed for a supported public video post/Reel. Send the validated URL on user activation. No visitor site account is required. Outbound social cards are ordinary links. | Private, inactive, age-restricted or embed-disabled accounts and Stories are ineligible. Never promise a private post can play. Keep original link visible, respect provider limits/Retry-After and avoid repeated automatic attempts. Verify current integration access at deployment. |
| WhatsApp click-to-chat | Use the published public business number and optional URL-encoded draft. Trigger on a visitor’s explicit selection. No messaging API credential is required for link handoff. | Requires an active destination account. Give a general action if no project applies. The provider owns app/Web opening, login and delivery. No automatic send, delivery callback or retry. Visitor can try again. |
| Transactional email | Server-authenticated sender or managed identity sends reset mail to the stored admin address. Queue only on eligible requests. Credentials stay server-side. | Redact reset URLs. Retry temporary failures with backoff within token lifetime, deduplicating the job. On terminal failure alert operations. Timeout/limits configurable. A fresh request remains available. |
| Private image storage | Backend service identity writes verified images and derivatives. Public reads go through the live-reference rule. Provider and physical storage remain open. | Enforce timeouts, size limits and bounded retries. Unfinished writes remain private. Clean orphaned objects and test restoration with the database. |

**Verified provider findings, 13 December 2026.** YouTube’s official help describes owner-controlled embedding and viewing restrictions. Meta documents supported post types and account/content restrictions. WhatsApp documents app/Web handoff and editable prefilled text. These sources establish provider behaviour. Product fallback presentation is a proposal. [YouTube Help](https://support.google.com/youtube/answer/171780?hl=en) · [Meta Instagram embed documentation](https://developers.facebook.com/documentation/instagram-platform/oembed) · [WhatsApp Help](https://faq.whatsapp.com/5913398998672934/?locale=en_US)

<a id="section-13"></a>

## 13. Business rules and system states

| Rule and basis | Condition and expected behaviour | Exceptions and related features |
| --- | --- | --- |
| BR-01 · Public visibility, confirmed 2A | Anonymous reads resolve only currently published records and children. Saving drafts and preview never publish. | Authorized private preview uses a separate route. FR-001–FR-005, FR-010–FR-011. |
| BR-02 · Four destinations, confirmed brief | Keep Stark, YouTube, Instagram and Edits in reference order on home. A section can be empty. | Optional artwork has fallbacks. FR-001, FR-016. |
| BR-03 · Fixed film, confirmed 1B | MVP has one Stark record. Admin can edit its details and children, with no create-film feature. | Additional records begin with Phase 2. FR-002, FR-012, FR-017. |
| BR-04 · Social targets, confirmed interview | YouTube cards target YouTube only. Instagram cards target Instagram or YouTube per admin choice. | Gallery membership stays fixed if destination changes. FR-003–FR-004, FR-013. |
| BR-05 · Project grouping, confirmed interview | A project can contain images and/or videos under one description. Any admin-made edit is eligible. | Proposed publish minimum is one media entry. FR-005, FR-014. |
| BR-06 · Playback and input, confirmed interview | Trailers and project videos use pasted YouTube/Instagram links and supported in-page playback. | Provider restrictions can prevent playback. Preserve original link as proposed fallback. FR-002, FR-005–FR-006, FR-012, FR-014. |
| BR-07 · Enquiry channel, confirmed interview | Enquiries are handed to WhatsApp. The visitor decides whether to send. | Missing number disables the action. General and contextual drafts are proposed. FR-007, FR-016. |
| BR-08 · Editorial authority, confirmed interview/3B | Only active admin edits content. Password recovery goes to the registered admin mailbox. | A valid reset token can authorize a password change only. FR-008–FR-014, FR-016. |
| BR-09 · Order and duplicates, proposed | Sort collections by first publish time then ID. Preserve child order. Separate cards may share a URL. | Retrying one create request cannot create two cards. FR-003–FR-005, FR-013–FR-014. |
| BR-10 · Release consistency, confirmed 2A / derived | Publish a complete snapshot atomically. Withdraw it and restore the last released version. Retain newer working changes privately. | Revalidate assets on restore and reject stale writes. FR-010–FR-016, FR-017. |
| BR-11 · Rights and removal, confirmed 4A / derived | Admin obtains needed rights externally. A withdrawal hides public records and images without other live references. | No permission evidence is collected in the panel. Prior downloads are outside site control. FR-011–FR-015. |
| BR-12 · Private data, proposed | Keep credentials, drafts and tokens private. Public contact uses the business number. No visitor profiles or captured enquiry text. | The external providers process their own interactions. FR-006–FR-009. |
| BR-13 · Presentation, confirmed 5A / proposed details | Follow the circular-monogram reference. About appears only with published copy. Contact has a defined unavailable state. | A missing optional image cannot break navigation. FR-001, FR-016. |
| BR-14 · Later films, confirmed later capability / proposed navigation | A Phase 2 film has independent content, stable URL and visibility. More films appears when additional live films exist. | Stark keeps /stark and its home card. FR-017. |

#### Content state transitions

```mermaid
stateDiagram-v2
  [*] --> Draft
  Draft --> Live: Publish working revision
  Live --> Live: Publish newer revision
  Live --> Hidden: Unpublish
  Hidden --> Live: Restore last release or publish current draft
```

Editorial visibility. Saving a working revision is allowed in every state and preserves its current public visibility.

| From → to | Actor and trigger | Effect on working/public data |
| --- | --- | --- |
| New → Draft | Admin creates a supported item or system provisions a singleton | Initial working snapshot, no public release. |
| Draft / Live / Hidden → same visibility | Admin saves a draft | Replace working pointer and advance version. Public pointer unaffected. Show “Unpublished changes” on Live when working differs. |
| Draft / Hidden / Live → Live | Admin explicitly publishes the latest validated working snapshot | Update live and last-published pointers. First publication sets a stable timestamp. |
| Live → Hidden | Admin confirms Unpublish | Clear live pointer. Keep last release, working content and restoration path. |
| Hidden → Live | Admin confirms Restore | Revalidate and reuse last published revision. Newer private changes remain pending. |
| Any → same state | Cancel, validation failure, conflict or unauthorized request | No committed transition. Report an actionable result to an authorized actor. |

**Forbidden transitions.** Restore from never-published Draft, Unpublish from Draft, publish a stale working version, silently replace a live snapshot during Save, and create an additional MVP film. Replays with the same accepted operation key return the prior result. A different conflicting transition receives a conflict.

**Other states.** Uploads start Pending and move to Ready or Failed. A failed asset needs a valid new upload to become usable. A session is Active until revoked or expired. A reset token is Issued until consumed, invalidated or expired. These terminal credentials cannot become active again.

<a id="section-14"></a>

## 14. Non-functional requirements

These are proposed verification baselines. The owner has supplied no production traffic forecast, hard SLA or contractual performance target. Test the site’s own pages separately from third-party playback.

| ID and quality | Proposed requirement or open decision | Verification |
| --- | --- | --- |
| NF-01 · Performance | At 390 CSS px on a documented mid-tier mobile browser profile, 1.6 Mbps downstream and 150 ms RTT, the home page’s median LCP across five cold loads is at most 2.5 s. Measure without activating a player. | VT-07 records profile, content and median. Real-user p75 target is open. |
| NF-02 · Scalability | Proposed baseline of 100 published cards per social section, 50 projects and 20 concurrent anonymous readers for 5 minutes. No inconsistent page order or server errors in the run. Larger traffic/capacity target open. | VT-07 exercises pagination and mixed public reads. |
| NF-03 · Availability | Monitor public home, protected sign-in reachability and one known public asset. Alert the operator after 3 failed checks at proposed 5-minute intervals. Uptime commitment is open. | VT-08 simulates a failed probe and recovery. |
| NF-04 · Reliability | Retrying a keyed mutation causes at most one effect. A release failure cannot expose a partial snapshot. | VT-01 and VT-03 force an interrupted write and inspect both views. |
| NF-05 · Accessibility | Proposed target WCAG 2.2 AA for the site-controlled UI. Check keyboard traversal, visible focus, labels, alt text, announcements, reflow, reduced motion and contrast. Provide synchronized captions for owner-controlled prerecorded videos with speech and describe essential visuals as applicable. | VT-04 combines keyboard/screen-reader checks and automated checks. Document third-party control limitations. |
| NF-06 · Compatibility | Proposed support for the current and previous stable major versions of Chrome, Edge, Firefox and Safari, plus iOS Safari and Android Chrome. Test links and usable layouts at 320, 390, 768 and 1280 px. | VT-04 records browser/OS versions, viewport and failures. |
| NF-07 · Maintainability | Document configuration names and safe defaults, revision invariants, recovery instructions and how a new operator validates media/contact providers. | VT-06 and VT-08 rehearse setup and recovery from written steps. |
| NF-08 · Observability | A failed upload, reset delivery, publication or server error has a redacted event and correlation ID visible to the operator. | VT-08 correlates one staged failure per operation with a safe log entry. |
| NF-09 · Backup/recovery | Proposed daily encrypted backups, 30-day rolling retention, recovery point ≤24 h, recovery time ≤8 h, quarterly restore rehearsal. Final budget and service levels are open. | VT-06 times restore and checks records, images, withdrawal reconciliation and admin access. |
| NF-10 · Language and text | Proposed English interface at launch. Preserve Unicode names, descriptions and URLs after encoding. Interface copy is replaceable for future localization. | VT-04 checks non-Latin titles in content and WhatsApp drafts. |

Accessibility reference verified 13 December 2026. Final conformance requires testing the implementation. [W3C WCAG 2.2](https://www.w3.org/TR/WCAG22/)

<a id="section-15"></a>

## 15. Security and privacy requirements

The confirmed authentication method is admin email/password with recovery by email. Controls below are engineering requirements derived from that choice. Numeric limits are proposed configuration defaults and can be tuned after operational review.

| ID and control | Observable behaviour | Verification |
| --- | --- | --- |
| S-01 · Authentication and passwords | Privately provision the admin. Use HTTPS, a salted adaptive password hash such as Argon2id and a maintained password-verification library. Proposed minimum 15 characters, support at least 64, allow paste/password managers and reject commonly compromised passwords. No plaintext password storage or default shared credential. | AT-008, AT-009, VT-02 |
| S-02 · Authorization and private content | Deny private actions by default and check site, role and enabled session on every private route/API. Public lists, detail, thumbnails, derivatives and caches expose only live references. Preview is private, no-store and excluded from indexing. | AT-010, AT-011, AT-015, VT-01 |
| S-03 · Sessions | Use opaque server-validated sessions and secure, HttpOnly, appropriately scoped cookies with SameSite protection. Rotate at login, invalidate on logout/reset/disable. Proposed 30-minute idle and 12-hour absolute lifetime. Use no-store for private views and revalidate access when returning to them. | AT-008, AT-009, VT-02 |
| S-04 · Account recovery | Generic request receipt and comparable processing time, including for unknown accounts. Use unpredictable single-use reset tokens, store digests, proposed 30-minute expiry, configured trusted origin and no secret-bearing analytics or referrer leaks. Completing reset invalidates all previous sessions/tokens. | AT-009, VT-02 |
| S-05 · Requests and persistence | Verify CSRF proof/origin on cookie-authenticated mutations. Encode plain text by output context, use parameterized data access and allowlisted field schemas. Reject unexpected fields. Apply version preconditions to editorial writes. Safe reads never mutate publication or credentials. | VT-02, VT-03 |
| S-06 · Image handling | Proposed JPEG, PNG, WebP allowlist, 8 MiB and 24 megapixels per input. Check actual format and decoded dimensions, re-encode, strip metadata, use generated keys and isolate raw bytes from public delivery. Detect oversize before expensive processing. | AT-015, VT-02 |
| S-07 · Links and embeds | Parse HTTPS links against approved platform hosts and paths. Construct embeds using official adapters. Never render pasted markup or direct a general server-side fetch to a user-supplied host. Limit player/script origins to the selected services. | AT-006, AT-013, VT-02 |

#### Privacy, retention and operating controls

| ID and control | Observable behaviour | Verification |
| --- | --- | --- |
| S-08 · Throttling | Suggested initial limits are five failed logins per account/origin combination per 15 min and three reset requests per address per hour, with an additional origin limit. Rate-limit upload count and bytes, use bounded backoff and expose controlled retry guidance without identifying registered emails. | AT-008, AT-009, VT-02 |
| S-09 · Secrets and audit | Keep server credentials in managed secrets or equivalent restricted configuration, encrypt backups/private stores and use TLS in transit. Restrict operational logs to authorized operators. Record action, outcome, target ID and time. Exclude passwords, reset URLs, tokens, contact number, private content and enquiry text. | VT-02, VT-08 |
| S-10 · Visitor privacy | Anonymous browsing needs no account or persistent visitor ID. Defer third-party embeds until activation and identify the provider. Public contact uses an owner-approved business number. Publish a short, accurate privacy notice explaining handoffs, embeds and contact for removal requests. | AT-006, AT-007, VT-05 |
| S-11 · Retention and removal | Proposed defaults: cleanup expired recovery/session data within 24 h of expiry, unreferenced failed/orphan uploads after 7 days, operational/audit logs after 90 days, rolling backups after 30 days. Recheck references. Keep selected editing/restore revisions. Establish older-history retention before launch. | VT-05, VT-06 |
| S-12 · Administrative recovery and access | Separate service credentials from human administration. Restrict production and backups by least privilege. If the sole mailbox is lost, verify the owner outside the site before rotating credentials. Revoke sessions and log the recovery. | VT-02, VT-06 |

**Removal request.** Admin promptly unpublishes affected content and checks every other live reference to an affected image. Verify the requester outside the site. A verified permanent erasure is an operator task covering current objects, derivatives and applicable revisions. Preserve a minimal protected removal record so restorations can reapply removals before public access. Backups expire on the approved cycle. The admin does not upload permission paperwork.

**Jurisdiction and consent.** The owner has not specified the launch markets, audience age mix, hosting region or applicable binding policy. Confirm privacy wording, provider disclosures, any required consent mechanism and retention with the responsible owner before production. No jurisdiction-specific legal conclusion is assumed. An embed activation supplies a product signal and must not be represented as universal legal consent.

**Security references reviewed 13 December 2026.** These underpin implementation controls and the review plan. [OWASP Authorization](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html) · [Password Storage](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html) · [Forgot Password](https://cheatsheetseries.owasp.org/cheatsheets/Forgot_Password_Cheat_Sheet.html) · [Session Management](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html) · [File Upload](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html)

<a id="section-16"></a>

## 16. Notifications and communications

| ID / trigger | Recipient, content and preference | Delivery, failure and verification |
| --- | --- | --- |
| NT-01 · Eligible reset request | Registered admin mailbox. One transactional email with trusted-site link, expiry, ignore-if-unrequested wording and no password. Required for account recovery. | Queue idempotently, retry transient failure within token lifetime, abandon expired jobs and alert the operator on persistent failure. Uniform web receipt. AT-009 and VT-08. |
| NT-02 · Editorial action | Acting admin. Inline validation, draft saved, published, hidden, restored, conflict or session-expired feedback. Required while using the UI. | Display on confirmed operation outcome. For a lost response check state before offering replay. Announce status to assistive technology. AT-010, AT-011 and VT-04. |
| NT-03 · Operational incident | Proposed designated operator through configured monitoring channel. Redacted component, time and correlation ID. Required for release-critical faults. | Group duplicate alerts, record recovery and allow operator-managed routing. VT-08. |

The website hands enquiries to WhatsApp under FR-007. Sending and message notifications are controlled there. The product has no marketing mail, SMS, browser push or visitor notification preferences.

<a id="section-17"></a>

## 17. Analytics and reporting

**Proposed launch policy.** Keep essential redacted operational metrics. Business-event collection is optional and disabled until the owner chooses a lawful, privacy-preserving configuration. Product event definitions below can be tested in staging without enabling visitor tracking in production. Product success targets remain open.

| Metric / event | Definition and calculation | Reporting, limits and verification |
| --- | --- | --- |
| M-01 · Section choices | Count accepted home-card selections by section, using section_open and one of the four section keys. | Optional aggregate daily totals, no visitor ID. Keyboard and pointer each count one activation. VT-05. |
| M-02 · Social handoffs | Count social_open by section and destination platform. Instagram-to-YouTube stays in the Instagram section. | Optional daily totals. A click gives no evidence of a platform view. AT-004 and VT-05. |
| M-03 · Video activations | Count explicit play_request by provider and placement (film/project). Exclude preload and repeat event dispatch for the same activation. | Optional. No claim about completion or actual play duration. AT-006 and VT-05. |
| M-04 · Project enquiry intent | 100 × project-context whatsapp_open events / edit_detail_view events for the same period. Zero denominator → unavailable. Count general Contact separately. | Event ratio, may exceed 100% for repeat clicks. Never label it messages sent or unique-person conversion. AT-007 and VT-05. |
| M-05 · Operational failure rate | 100 × failed operations / attempted operations by type and period. Show count and unavailable if denominator is zero. Distinguish validated user errors from server/delivery failures. | Required operational counters. Redacted logs/provider status accessible to operator. VT-08. |

Reporting proposal is aggregate operational views and, only if enabled, daily business counts. No analytics dashboard or export for public visitors or the admin is required in MVP. Never send titles, phone numbers, full URLs, messages, cookies or credentials into product analytics. Exclude previews, test activity and admin actions from public metrics.

<a id="section-18"></a>

## 18. Edge cases and exception handling

| ID / trigger | Expected behaviour and visitor/admin feedback | Consistency and recovery |
| --- | --- | --- |
| EC-01 · Section has no released items | Show a section-specific empty state and Home/Back action. No fake sample content. | Collections return a successful empty result. Publishing the first item populates the section. |
| EC-02 · Draft has missing required fields | Allow incomplete safe draft. On Publish show specific fields and affected rows. | Keep last live snapshot intact. Correct the draft and publish again. |
| EC-03 · Invalid destination or mismatched provider | Explain permitted link format and selected provider. Reject the invalid supplied value. | No invalid URL saved or made live. Admin pastes a supported link. |
| EC-04 · Provider outage, disabled embed or private post | Leave other media and text usable. Keep original link, show Retry for a detectable error. Never promise playback or successful external access. | No media or credential changes. Admin can later replace the link and publish. |
| EC-05 · No WhatsApp destination or visitor cancels | Missing number shows contact unavailable. Closing WhatsApp leaves the portfolio usable. | No lead, delivery status or message is created. Admin can publish a valid destination. |
| EC-06 · Anonymous private request or expired session | Redirect browser to sign-in or return 401/403. Private draft and asset URLs reveal no content. Prompt reauthentication. | No unauthorized write. Recover last saved private draft after login. |
| EC-07 · Duplicate submit / lost network reply | Show pending status and fetch current state. Retry the same logical action using the original operation key. | One record/revision/transition/mail job per accepted request. Conflicting reuse returns a conflict. |
| EC-08 · Concurrent edits or stale preview | Explain that a newer change exists. Offer reload and reapply. | Reject stale update/publish with no overwrite. Preserve the first committed change. |
| EC-09 · Large, corrupt, unsupported or interrupted upload | Show the file-level failure and accepted limits. Retry a valid file or inspect pending status. | Failed asset cannot be published. Isolate partial bytes and clean abandoned objects. |
| EC-10 · Withdrawal, broken link or shared image | Hidden detail and unknown detail give a neutral unavailable response. Remove gallery entry. Shared image stays usable for other live items. | Public reads and all controlled variants agree. Restore only the released revision. |
| EC-11 · Reset mail delayed, token expired or reused | Generic receipt. Email queue retries. Reset page offers a new request for expired/used token. | Only a valid submission changes password. Repeated redemption has no effect. |
| EC-12 · Release or storage failure mid-operation | Admin receives failure or pending status, with retry guidance and correlation ID when useful. | No partially public revision. Reconcile media/write status before replay. |
| EC-13 · Last admin loses mailbox access | Display normal recovery choices. Handle exceptional ownership verification offline. | Authorized operator rotates credentials and revokes sessions. Public content remains independent. |
| EC-14 · Withdrawal followed by disaster restore | Keep restoration isolated. Reconcile removals and latest approved state before reopening. | Validate withdrawn URLs, asset variants and account revocations. Rehearse in VT-06. |
| EC-15 · Phase 2 item hidden or last extra film removed | Remove that film’s entry and detail. Hide More films entry if none remain. | Keep Stark and unrelated films intact. Restore applies only to the selected item. |

<a id="section-19"></a>

## 19. Assumptions, constraints and dependencies

#### Assumptions — proposed unless confirmed separately

| ID | Assumption and source | Impact if different |
| --- | --- | --- |
| AS-01 | One site owner operates one preprovisioned admin identity. The owner confirmed the admin role as the only sign-in role. | Multiple editors require separate identities, role rules and attribution. |
| AS-02 | English public/admin copy, primarily visual content, Unicode names supported. No operating language specified. | Add translation, language selection and localized assets if requested. |
| AS-03 | Admin supplies images/thumbnails directly and has a public-facing business WhatsApp number. | Choose a different image intake or contact provisioning process before launch. |
| AS-04 | Four fixed home cards, optional About copy, private admin entry, first-image project covers and stable list sorting suit the initial catalogue. | Adjust FR-001, FR-005 or FR-016 and the visual acceptance checks. |
| AS-05 | Public-ready inputs can use eligible provider embeds. External rights are cleared by the admin, per decision 4A. | Supply different public media, withdraw affected items or retain original-link fallback. |

#### Constraints

| ID | Constraint and source | Impact |
| --- | --- | --- |
| CON-01 | Personal social-marketing site. Public browsing, admin-only sign-in, WhatsApp enquiries and two external video providers are confirmed. | Defines access, public data boundary and integration tests. |
| CON-02 | Owner selected Stark-only launch and deferred additional-film creation. | MVP must exclude creation in UI and server operations. |
| CON-03 | First circular-monogram visual reference selected. Actual artwork, copy and usage permissions are separate launch inputs. | Match visual structure while using cleared production assets. |
| CON-04 | No required stack, hosting vendor, budget, traffic forecast or delivery date supplied. | No procurement or service commitment is authorized by this specification. |

#### External dependencies

| ID | Dependency and owner | Delivery impact |
| --- | --- | --- |
| DEP-01 | Owner-controlled brand artwork, film text, trailer, character photos, thumbnail/link pairs, project media and public number. | Needed for the real-content launch acceptance run. |
| DEP-02 | Eligible YouTube and Instagram sources and provider availability/policies. External provider plus content owner. | Affects live playback and outgoing links. Use controlled fixtures plus manual live checks. |
| DEP-03 | Verified admin mailbox and transactional sender. Operator and owner. | Required to launch with the selected recovery mechanism. |
| DEP-04 | Domain/TLS, application runtime, private storage, data store, secrets, backups and monitoring. Assigned operator pending. | Needed for production deployment, recovery and maintenance. |
| DEP-05 | Owner decision on launch market/privacy wording, retention, capacity and budget. | Needed before production activation. See §24. |

<a id="section-20"></a>

## 20. Risks and mitigation

Qualitative probabilities and impacts are proposed planning estimates, not measured incident rates. Severity combines likelihood and consequence. “Operator” names a function, with the individual to be assigned before launch.

| ID / risk | Probability / impact / severity | Mitigation | Contingency / responsible party |
| --- | --- | --- | --- |
| RK-01 · An external video becomes restricted | Medium / medium / medium | Use eligible test links, keep original-platform fallback and author preview. | Replace the source or withdraw the entry. Admin. |
| RK-02 · A private draft or withdrawn photo appears publicly | Medium / high / high | Enforce live-reference checks across responses and caches. Exercise shared-image tests. | Withdraw affected records, purge controlled derivatives and review access logs. Operator. |
| RK-03 · Sole admin loses access | Medium / high / high | Verify recovery mailbox and sender before launch. Rehearse reset and credential rotation. | Verify owner offline and revoke old sessions. Owner and operator. |
| RK-04 · Rights to client media or portraits are withdrawn | Medium / high / high | Admin clears rights externally and can unpublish immediately. | Remove affected references, follow verified erasure procedure and reconcile future restores. Admin. |
| RK-05 · Contact number changes or is unsuitable for publication | Medium / high / high | Preview public destination, publish controlled business number and test app/Web handoff. | Withdraw or correct settings. Admin. |
| RK-06 · Media traffic or storage exceeds budget | Medium / medium / medium | Use image derivatives, external video hosting, size limits and usage monitoring. | Review capacity with owner, adjust approved limits or hosting. Operator and owner. |
| RK-07 · A deployment or migration loses editorial history | Low / high / high | Test schema changes on a non-production copy, back up data/media and rehearse restoration. | Roll back or restore in isolation and verify latest withdrawals. Operator. |
| RK-08 · Click metrics are interpreted as completed client enquiries | Medium / medium / medium | Report WhatsApp clicks as intent and keep messages private. | Correct reports and metric definitions. Owner. |
| RK-09 · Mockup artwork is mistaken for approved production content | Medium / medium / medium | Use only owner-cleared production files. Track asset handoff separately. | Display approved fallback assets or delay affected launch content. Admin. |
| RK-10 · Production privacy or retention decisions are unresolved | Medium / high / high | Confirm market, notices, providers, retention and optional analytics before public launch. | Keep optional tracking disabled and hold production approval until applicable obligations are settled. Owner. |

<a id="section-21"></a>

## 21. Deployment and operational requirements

| ID and capability | Expected operational behaviour | Acceptance evidence |
| --- | --- | --- |
| OP-01 · Environments | Separate development/test and production data, secrets, storage and mail. Provide production-like staging or an equivalent isolated release candidate for recovery and provider checks. Use synthetic fixtures outside production. | Inventory of environments and a successful isolated acceptance run. VT-06, VT-08. |
| OP-02 · Configuration | Configure trusted origin, HTTPS, secret material, session/reset times, sender, storage identity, limits, backup and monitoring destinations outside source code. Store public portfolio preferences as versioned settings. | Fresh environment can be provisioned from documented inputs. Sensitive values stay out of public responses and logs. VT-02, VT-08. |
| OP-03 · Build and deployment | Produce a versioned release. Before promotion run lint/static checks where applicable, unit, integration, permission and public/admin smoke tests. Gate promotion on release-critical results. CI provider is open. | Recorded release version, test results and approval. VT-08. |
| OP-04 · Migrations | Apply versioned data changes with backup and a tested forward/reversal plan. Provision the Stark/settings singletons and verified admin mailbox. Use a private one-time set-password flow for initial access. Phase 2 preserves stable IDs and existing live/draft pointers. | Rehearsal on a populated database, including rollback or restore. AT-017, VT-06. |
| OP-05 · Monitoring and error response | Monitor public pages, auth, mail failures, storage, backup age and release errors. Record structured redacted logs, alert the assigned operator and link failure to a correlation ID. | A simulated failure alerts its owner and clears on recovery. VT-08. |
| OP-06 · Backup and restore | Back up database, media and necessary configuration securely. Recover into isolation, reconcile removals/revocations, rotate secrets as needed and validate media, roles and public visibility before reopening. | Timed full restore evidence against NF-09 and an inventory of recovered objects. VT-06. |
| OP-07 · Rollback and maintenance | Keep a known-good application version. Roll back only if data is compatible. Otherwise restore or forward-fix using the tested plan. Recheck provider embeds, contact and mail after provider or application changes. | Rehearsed rollback and an assigned owner for policy, patching, credentials and provider monitoring. VT-06, VT-08. |
| OP-08 · Verified permanent removal | Authorized operator verifies request with the owner, withdraws public references, removes applicable live/retained data and derivatives, then records a minimal removal instruction for disaster recovery. Do not expose a public erasure API. | Isolated removal and restore rehearsal with a shared image and retained backups. VT-05, VT-06. |

**Production configuration gate.** Supply the domain, mailbox, sender, business contact, cleared media and privacy copy. Name an operator, escalation channel and recovery budget.

<a id="section-22"></a>

## 22. Testing and acceptance criteria

**Test design.** Each FR has two Given/When/Then criteria in §8, one named acceptance test below and one traceability row in §23. Tests are specifications for the future implementation. The document review in §25 does not constitute software execution.

**Fixtures.** Use one enabled admin, an expired session, an unknown mailbox and fake email delivery. Include live, never-published and hidden items, a newer working copy, shared and private-only images, two public characters, known good/restricted media fixtures, both Instagram destinations, personal and commissioned mixed-media projects, non-Latin titles, and a withdrawn project. Use synthetic credentials, numbers and images in automation.

| Acceptance test | Requirement | Verification method and fixture |
| --- | --- | --- |
| AT-001 | FR-001 Homepage and navigation | Confirm all four routes at 390 and 1280 CSS px, then repeat with missing artwork and keyboard-only navigation. |
| AT-002 | FR-002 Stark film details | Compare the public film against fixtures with reordered characters, an empty trailer list and a withdrawn film. |
| AT-003 | FR-003 YouTube gallery and outgoing links | Verify the actual outbound URL per item and repeat against a gallery containing live, draft and hidden fixtures. |
| AT-004 | FR-004 Instagram gallery and per-item destinations | Verify both destination types from the same gallery and confirm a host/platform mismatch cannot reach the live page. |
| AT-005 | FR-005 Edits gallery and mixed-media projects | Read mixed, image-only and video-only projects by list and deep link. Repeat after a title change and withdrawal. |
| AT-006 | FR-006 Embedded trailers and edit videos | Use deterministic provider fixtures for load, delay and failure, then manually check cleared public sample links on both services. |
| AT-007 | FR-007 WhatsApp enquiries | Inspect general and contextual links, exercise app/Web handoff, then cancel the draft and repeat with no number configured. |
| AT-008 | FR-008 Admin sign-in, session and sign-out | Check successful login, generic denial, logout, expired sessions and server-side denial of direct private operations. |

#### Admin, publication and later-release acceptance

| Acceptance test | Requirement | Verification method and fixture |
| --- | --- | --- |
| AT-009 | FR-009 Password recovery by email | Compare recovery responses, exercise delayed mail and double redemption, then check sessions and old credentials. |
| AT-010 | FR-010 Admin dashboard, draft saving and preview | Compare preview with live output, test reload after a successful save, and exercise stale edits and cancellation. |
| AT-011 | FR-011 Publish, unpublish and restore | Exercise publish, withdraw and restore using live, private and shared images. Repeat the same transition request and check its audit outcome. |
| AT-012 | FR-012 Maintain Stark, trailers and characters | Create, reorder, replace and remove child rows and verify the MVP singleton through the UI and protected operations. |
| AT-013 | FR-013 Maintain the two social galleries | Cover both section forms, permitted targets, invalid targets, duplicate requests and replacement thumbnails. |
| AT-014 | FR-014 Maintain Edits projects | Author a mixed project, re-order the media, attempt an empty release and verify stable deep links after a rename. |
| AT-015 | FR-015 Image upload and controlled delivery | Check valid images, invalid types, configured limits, interrupted uploads, private derivatives and shared-asset withdrawal. |
| AT-016 | FR-016 Site artwork, About and WhatsApp settings | Compare draft/live settings, replace the business number, remove optional copy and withdraw/restore settings. |
| AT-017 | FR-017 Additional film pages and film discovery | Upgrade a populated MVP installation, publish and withdraw a second film, and compare original Stark identity, revisions and URLs. |

#### Cross-cutting verification and release gates

| Verification ID / method | Evidence and pass condition |
| --- | --- |
| VT-01 · Integration / permission / public reads | Compare anonymous and authorized results for live, draft and hidden records, preview, deep links, thumbnails and controlled derivatives. Simulate mid-release failure and check no partial publication. |
| VT-02 · Security / API / unit | Verify server-side auth/roles, session rotation and revocation, reset race/expiry, CSRF, structured validation, redaction, password protection, URL allowlists, image format/size and throttling using benign fixtures. |
| VT-03 · API / concurrency / reliability | Two tabs write with the same version. Replay accepted mutations and lost responses. Confirm one effect per operation key, one transition event, field-level errors and no stale overwrite. |
| VT-04 · UI / accessibility / compatibility | Keyboard and screen-reader pass on all public/admin journeys, zoom/reflow/contrast, reduced motion, visible focus, errors and dialogs. Geometries and browsers as in §14. Check Unicode, deep links, empty states and mobile menu. |
| VT-05 · Privacy / analytics / removal | Inspect staging network, persistence and reports before/after Play, WhatsApp action, withdrawal and erasure. Confirm optional events off by default, zero forbidden fields, correct metric arithmetic and no message-sent claim. |
| VT-06 · Operations / recovery / migration | Restore database and media into isolation. Validate prior withdrawals, credentials, stable links and shared assets. Measure the recovery window. Rehearse Phase 2 on an MVP data set when that release is due. |
| VT-07 · Performance / load | Run the documented cold-load and concurrency fixtures. Record site-controlled timings, ordering, errors and test environment. Compare with proposed limits or approved replacement thresholds. |
| VT-08 · Operational integration / regression | Exercise deploy, rollback, mail retries, outage alerts, cache/asset coherence and redacted error reporting. Run AT-001–AT-016 after any material public/admin change. |

**MVP acceptance.** Pass AT-001–AT-016 and applicable VT checks on staging. Demonstrate denial of film creation in MVP, a real cleared trailer and character/photo pair, two gallery target types, one mixed personal project, valid password recovery and the production contact handoff. Resolve production gates in §24. No open issue may expose private content, lose editorial data or block a required visitor/admin journey. Record owner acceptance separately.

**Complete described product.** After the Phase 2 update, pass AT-017, repeat all MVP regression checks and prove existing Stark, project and social content survives migration. Uncommitted future ideas do not expand this acceptance boundary.

**Regression priorities.** Repeat visibility/asset checks whenever caching changes, link-provider tests whenever accepted URL handling changes, and recovery tests whenever authentication/email configuration changes. Distinguish deterministic automated coverage from provider-dependent manual playback checks.

<a id="section-23"></a>

## 23. Requirement traceability matrix

IDs refer to the journeys in §9, pages in §10, entities in §11, controls in §15 and tests in §22. “Specified” records document status. Implementation and acceptance remain pending. C = confirmed feature, P = proposed supporting capability, C/P = confirmed intent with proposed implementation details. Role codes V and A mean visitor and admin.

| Requirement ID | Requirement name | Priority | User role | Related workflow | Related page | Related data entity | Security implications | Acceptance test ID | Release | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| FR-001 | Homepage and navigation | Critical | Visitor | J-01 | P-01, P-17 | E-04, E-05, E-11, E-12 | S-02, S-10 | AT-001 | MVP | Specified C/P |
| FR-002 | Stark film details | Critical | Visitor | J-01, J-02 | P-02 | E-04, E-05, E-06, E-07, E-08, E-12 | S-02 | AT-002 | MVP | Specified C/P |
| FR-003 | YouTube gallery and outgoing links | High | Visitor | J-02 | P-03 | E-04, E-05, E-09, E-12 | S-07 | AT-003 | MVP | Specified C/P |
| FR-004 | Instagram gallery and per-item destinations | High | Visitor | J-02 | P-04 | E-04, E-05, E-09, E-12 | S-07 | AT-004 | MVP | Specified C/P |
| FR-005 | Edits gallery and mixed-media projects | Critical | Visitor | J-03 | P-05, P-06 | E-04, E-05, E-08, E-10, E-12 | S-02 | AT-005 | MVP | Specified C/P |
| FR-006 | Embedded trailers and edit videos | Critical | Visitor, admin | J-02, J-06 | P-02, P-06, P-13 | E-05, E-08 | S-07 | AT-006 | MVP | Specified C/P |
| FR-007 | WhatsApp enquiries | High | Visitor | J-03 | P-01, P-06 | E-05, E-10, E-11 | S-10 | AT-007 | MVP | Specified C/P |
| FR-008 | Admin sign-in, session and sign-out | Critical | Admin | J-04 | P-07, P-10 | E-01, E-02, E-13 | S-01, S-03 | AT-008 | MVP | Specified C/P |
| FR-009 | Password recovery by email | Critical | Admin | J-05 | P-08, P-09 | E-01, E-02, E-03, E-13, E-16 | S-01, S-04 | AT-009 | MVP | Specified C/P |
| FR-010 | Admin dashboard, draft saving and preview | Critical | Admin | J-04, J-06 | P-10, P-11, P-13 | E-04, E-05, E-13, E-14 | S-02, S-05 | AT-010 | MVP | Specified C/P |
| FR-011 | Publish, unpublish and restore | Critical | Admin | J-06, J-07 | P-10, P-11, P-13 | E-04, E-05, E-12, E-13, E-14 | S-02, S-05 | AT-011 | MVP | Specified C/P |
| FR-012 | Maintain Stark, trailers and characters | Critical | Admin | J-06 | P-12, P-13 | E-04, E-05, E-06, E-07, E-08, E-12 | S-02, S-06 | AT-012 | MVP | Specified C/P |
| FR-013 | Maintain the two social galleries | High | Admin | J-06 | P-11, P-12, P-13 | E-04, E-05, E-09, E-12 | S-02, S-07 | AT-013 | MVP | Specified C/P |
| FR-014 | Maintain Edits projects | Critical | Admin | J-06 | P-11, P-12, P-13 | E-04, E-05, E-08, E-10, E-12 | S-02, S-06, S-07 | AT-014 | MVP | Specified C/P |
| FR-015 | Image upload and controlled delivery | High | Admin, visitor | J-06, J-07 | P-12, P-14 | E-05, E-12, E-14 | S-02, S-06 | AT-015 | MVP | Specified P |
| FR-016 | Site artwork, About and WhatsApp settings | High | Admin | J-03, J-06 | P-01, P-14 | E-04, E-05, E-11, E-12 | S-02, S-10 | AT-016 | MVP | Specified P |
| FR-017 | Additional film pages and film discovery | High | Admin, visitor | J-08 | P-02, P-12, P-15, P-16 | E-04, E-05, E-06, E-07, E-08 | S-02, S-05 | AT-017 | Phase 2 | Specified C/P |

#### Supporting requirement verification

All 17 FRs have independent acceptance IDs. The supporting registers constrain those features. The mapping below assigns verification even when a rule is tested through several screens or system layers.

| Register items | Verification method and evidence |
| --- | --- |
| API-01–API-04, public data | AT-001–AT-005 and AT-015 with released, draft and hidden fixtures. Test bounded pagination across equal publication times and a withdrawal between page loads. Keep filters and a stable cursor, skip newly hidden results and deduplicate IDs within a browsing session. VT-01 and VT-07. |
| API-05–API-08, account access | AT-008–AT-009 and VT-02. Exercise all authentication, logout, request-reset and redemption cases. |
| API-09–API-12, draft work | AT-010 and AT-012–AT-014, AT-016–AT-017, VT-01 and VT-03. Check type restrictions, preview visibility and each length limit at and above the boundary. |
| API-13–API-15, state transitions | AT-011, VT-01 and VT-03. Validate every permitted/forbidden transition in §13, invalid assets and keyed retries. |
| API-16–API-17, images | AT-015 and VT-02–VT-03. Verify pending, ready, failed and retry states plus all derivative access. |
| BR-01–BR-08, public product and authority | AT-001–AT-014 and VT-01–VT-05. Cover each business rule through the FRs named in §13. |
| BR-09–BR-14, data and later films | AT-003–AT-007, AT-010–AT-017 and VT-01–VT-03. Verify order, privacy, withdrawal, restore and release gating. |
| P-01–P-17, J-01–J-08 and E-01–E-16 | Each feature row identifies its related screens, journeys and entities. Verify per-page states with VT-04, the privacy notice with VT-05 and data integrity with VT-01/VT-03/VT-06. Phase 2 uses AT-017. |
| EC-01–EC-05 | AT-001, AT-003–AT-007 and AT-011–AT-014. Exercise empty lists, incomplete data, bad links, provider refusal and abandoned handoff. |
| EC-06–EC-10 | AT-008, AT-010–AT-011, AT-015 and VT-01–VT-03. Validate access, replay, conflicts, uploads and withdrawn assets. |
| EC-11–EC-15 | AT-009, AT-011, AT-017 and VT-02, VT-06, VT-08. Validate reset expiry, failed release, exceptional recovery, restoration and later film withdrawal. |
| NF-01–NF-10, S-01–S-12, NT-01–NT-03, M-01–M-05, OP-01–OP-08 | Each row of §§14–17 and 21 names the relevant AT or VT check. Optional analytics are verified in staging. Production activation is gated separately. |

<a id="section-24"></a>

## 24. Open questions and decision register

#### Owner decisions recorded in discovery

| Decision ID | Question resolved | Selected decision and consequence |
| --- | --- | --- |
| DEC-01 | How should enquiries start? | WhatsApp. No website enquiry form or stored chat messages. Contextual draft wording is proposed. |
| DEC-02 | Who signs in? | Only admin. Other visitors can browse freely. |
| DEC-03 | Where may Instagram cards send visitors? | Admin selects Instagram or YouTube independently per item. YouTube section continues to link to YouTube. |
| DEC-04 | What is Stark and when can more films be added? | Stark is one specific short film. Owner selected 1B. Additional-film creation ships in a later software update. |
| DEC-05 | What is an edit? | A project with mixed media and one shared description. Any edit made by the admin is eligible, including personal work. |
| DEC-06 | How are trailers and project videos supplied? | Paste a YouTube or Instagram link for playback in the website. |
| DEC-07 | What is the publication workflow? | Owner selected 2A. Save draft, preview, publish, unpublish and restore. |
| DEC-08 | What is the admin sign-in and recovery method? | Owner selected 3B. Email/password with password reset by email. |
| DEC-09 | How is rights permission handled? | Owner selected 4A. Admin obtains any needed permissions outside the website. |
| DEC-10 | Which visual reference governs? | Owner selected 5A. Circular AC logo, dark background and glowing colored card borders. |

The Instagram brief originally specified YouTube as the destination. DEC-03 resolves this per item. The request to add films “later” could have meant a day-one admin tool. DEC-04 resolves this as a later release. DEC-05 supersedes the early description that framed all Edits as client work.

#### Open decisions and proposed defaults

| ID / status | Question and why it matters | Options and recommendation | Impact of delay / decision owner |
| --- | --- | --- | --- |
| OQ-01 · Production input | Which exact logo, card artwork, About copy, film details, photos, public video URLs and project examples are cleared for publication? | Supply cleared assets and captions/alternatives. Optional artwork can use branded fallbacks. | Fixtures allow development. Real-content launch review waits for portfolio owner. |
| OQ-02 · Production input | Which business WhatsApp destination and verified admin mailbox should production use? | Owner supplies a business-controlled number and recovery mailbox privately through setup. Approve general and contextual wording. | Blocks production enquiry/recovery verification. Owner. |
| OQ-03 · Production decision | Which launch markets, privacy wording, retention periods and applicable provider-consent choices govern? | Owner confirms applicable policy with qualified advice where needed. Proposed minimal data, optional analytics off, conditional provider loads. | Blocks production approval of privacy/retention. Owner and operator. |
| OQ-04 · Production decision | What hosting budget, region, traffic profile, service targets, sender, storage and recovery owner are available? | Existing managed services or a suitable new deployment. Use §14 targets for planning and approve an operational budget. | Architecture can proceed against capabilities. Procurement and commitments wait. Owner/operator. |
| OQ-05 · Proposed defaults in effect for development | Are the proposed About anchor, contact placement, media limits, supported URL forms, stable ordering, cover/empty states, text length and page sizes suitable? | Use §§8–15 and the field defaults below unless changed. Open to owner adjustment after reviewing the first prototype. | Reversible UI/config decisions, no discovery blocker. Owner/product. |
| OQ-06 · Open, optional | Should optional aggregate public metrics ever be activated, and who can see them? | Start disabled. If approved, name a reporting audience and set limits/retention before enabling. | No effect on launch features. Owner. |
| OQ-07 · Phase 2 only | Where should additional films be discovered and when will the later update ship? | Proposed More films link on Stark and a separate film list. Alternatives include a dedicated nav link. Date uncommitted. | No MVP dependency. Confirm presentation and date before Phase 2 build. Owner. |
| OQ-08 · Release sign-off pending | Who performs operational acceptance and formally approves the production release? | Name the owner representative and operator, record test evidence and a dated decision. | Production deployment requires an accountable approver. Owner. |

**Proposed field defaults.** Titles and character names ≤120 Unicode characters, video labels ≤160, alternative text ≤250, synopsis/description/About ≤5,000, supported URLs ≤2,048. Trim outer whitespace and count Unicode code points consistently in UI and backend. Article text is plain text with paragraph breaks. At limit accept, above limit show the field error. No price, billing tier, fixed quota of projects or commercial storage commitment has been agreed.

<a id="section-25"></a>

## 25. Final product handover

**Build target.** Deliver the public four-card portfolio and a private content-management panel. Stark is the sole film in MVP. Personal and commissioned Edits have identical project capabilities. The selected reference is the dark, circular AC design. Additional films are a separate release.

**Implementation map.** FR-001–FR-007 describe the visitor experience. FR-008–FR-011 control access and publication. FR-012–FR-016 cover the content editors, images and site settings. FR-017 describes the later film capability. The role matrix, routes, logical operations and entity register identify both sides of each workflow.

**Core contract.** Separate working and live revisions. Only the admin edits, previews and publishes. Withdrawal covers the page and any image with no other public reference. Video playback, WhatsApp and recovery mail have separate integration contracts.

**Quality and operational boundary.** Apply §§14–15 and run §22. Key risks are private-media exposure, loss of admin access, withdrawn rights and inconsistent restoration. Providers control external availability. A WhatsApp handoff measures enquiry intent.

#### Requirements QA record

| Check | Review performed against the specification | Outcome |
| --- | --- | --- |
| Completeness | Compared brief, both interview rounds and the chosen reference with scope, routes and feature inventory. | All four sections, mixed personal/client projects, email recovery, WhatsApp and deferred film creation represented. |
| Consistency | Traced a newer private draft through publish, unpublish and restore. Compared both social-provider mappings across UI, storage, API and tests. | Restore returns the last release. Instagram gallery membership stays independent of its destination. |
| Testability | Checked every feature against two named acceptance scenarios, a test entry and a full matrix row. | All 17 functional requirements mapped. Production and external-provider checks remain future tests. |
| Security and privacy | Reviewed anonymous/admin boundary for deep links, preview, asset variants, recovery, provider calls and message handoff. | Private assets and reset tokens have explicit access rules. Site collects no enquiry text. |
| Implementation readiness | Cross-checked role, route, operation, entity and release references, including MVP absence of Add film. | Build scope is specified. Production and Phase 2 gates are listed in §24. |
| Assumption audit | Compared decisions with proposed navigation, privacy choices, numerical targets, sample assets and vendor choices. | Owner choices are distinct from formal approval, future software test results and proposed technical targets. |

**Corrections made during review.** Added the privacy-notice route, specified retry handling beyond the replay window, and linked recovery mail and removal records to the operational data model.

**Readiness assessment.** The MVP is ready for engineering against the stated defaults. Production approval remains open until the owner supplies cleared content, public and recovery contact details, operating choices and the required acceptance evidence. The later film release has a defined functional baseline and an open navigation/date decision.
