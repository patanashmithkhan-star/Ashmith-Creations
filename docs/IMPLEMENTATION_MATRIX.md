# Requirements implementation matrix

243 unique source IDs, including the 17 features, 17 acceptance groups and 34 individual scenarios. Priorities for linked controls inherit the associated feature. Cross-cutting governance priorities below are delivery assessments. The complete wording and source decisions remain in PRD.md.

**Verified** means a specific local result supports the row. **Tested** means coverage exists and a provider, human review or broader environment remains. **Implemented** identifies a prepared control or runbook without completed operational acceptance. **Blocked** identifies an outstanding outside decision/input. Proposed assumptions are review items. No status grants launch approval.

## FR register

| Requirement ID | Requirement | Priority | Implementation area | Dependencies | Test case / evidence | Status |
|---|---|---|---|---|---|---|
| FR-001 | Homepage and navigation | Critical | React homepage, Django settings projection and CSS | Public settings and local artwork | AT-001 · home_sections_settings_and_routes; browser layouts | Verified |
| FR-002 | Stark film details | Critical | Stark detail and projections | Film revisions, photos, video player | AT-002 · stark_photographs_order_private_draft_and_removed_child | Verified |
| FR-003 | YouTube gallery and outgoing links | High | YouTube collection | Published social records and thumbnails | AT-003 · gallery_destinations_and_public_visibility; same_destination_separate_cards_page_stability | Verified |
| FR-004 | Instagram gallery and per-item destinations | High | Instagram collection | Per-record provider and canonical URL | AT-004 · gallery_destinations_and_public_visibility; browser social editors | Verified |
| FR-005 | Edits gallery and mixed-media projects | Critical | Edits collection and deep links | Ordered media, stable project ID | AT-005 · mixed_personal_project_draft_preview_and_stable_url | Verified |
| FR-006 | Embedded trailers and edit videos | Critical | Provider URL parser and public player | Eligible third-party video and visitor activation | AT-006 · validation_canonical_and_no_external_requests; providers.test.mjs; browser player | Tested |
| FR-007 | WhatsApp enquiries | High | WhatsApp general and project links | Published business number and WhatsApp | AT-007 · settings_publication_whatsapp_and_fallback; browser enquiry | Tested |
| FR-008 | Admin sign-in, session and sign-out | Critical | Owner identity, sessions and sign-out | Provisioned mailbox, database, secret | AT-008 · login_denials_session_expiry_revocation_and_logout; browser login/logout | Verified |
| FR-009 | Password recovery by email | Critical | Single-use reset and delivery worker | Registered mailbox, verified SMTP sender | AT-009 · password_recovery_privacy_hash_and_atomic_double_redemption; real_starttls_smtp_transport_on_loopback | Tested |
| FR-010 | Admin dashboard, draft saving and preview | Critical | Dashboard, revision editor and preview | Admin identity, revisions and optimistic version | AT-010 · dashboard_lists_filters_and_known_editors; keyed_racing_create_save_and_release; browser editor | Verified |
| FR-011 | Publish, unpublish and restore | Critical | Atomic publish, withdraw and restore | Pointers, immutable revisions, live-reference check | AT-011 · shared_media_visibility_withdraw_restore_and_erasure; record_isolation_transaction_rollback_retry_window | Verified |
| FR-012 | Maintain Stark, trailers and characters | Critical | Stark editor, trailers and characters | Reserved film slot, photos, typed video rows | AT-012 · stark_photographs_order_private_draft_and_removed_child; browser Stark editor | Verified |
| FR-013 | Maintain the two social galleries | High | YouTube and Instagram card editors | Verified image, provider and destination | AT-013 · gallery_destinations_and_public_visibility; browser social editors | Verified |
| FR-014 | Maintain Edits projects | Critical | Mixed-media project editor | Image upload, supported video URL, project payload | AT-014 · mixed_personal_project_draft_preview_and_stable_url; browser mixed project | Verified |
| FR-015 | Image upload and controlled delivery | High | Image intake, private storage and delivery | Pillow, file/S3 storage, relational references | AT-015 · asset_verification_limits_strip_metadata_and_previews; interrupted_upload_cleans_partial_files_and_can_retry | Verified |
| FR-016 | Site artwork, About and WhatsApp settings | High | About, artwork and contact editor | Singleton settings revision and release controls | AT-016 · settings_publication_whatsapp_and_fallback; browser settings | Verified |
| FR-017 | Additional film pages and film discovery | High | Later film update and discovery | Phase 2 release, stable film IDs, existing Stark | AT-017 · release_rehearsal; phase_two_populated_upgrade_and_original_routes; downgrade_stops_serving_additional_films_and_their_unique_assets | Verified |

## AT register

| Requirement ID | Requirement | Priority | Implementation area | Dependencies | Test case / evidence | Status |
|---|---|---|---|---|---|---|
| AT-001 | Confirm all four routes at 390 and 1280 CSS px, then repeat with missing artwork and keyboard-only navigation. | Critical | React homepage, Django settings projection and CSS | Public settings and local artwork | AT-001 · home_sections_settings_and_routes; browser layouts | Tested |
| AT-001a | Given a clean mobile browser, when the visitor selects each of the four cards, then each named section opens without a login prompt. | Critical | React homepage, Django settings projection and CSS | Public settings and local artwork | AT-001 · home_sections_settings_and_routes; browser layouts | Verified |
| AT-001b | Given absent card artwork, when home loads at desktop width, then all four labels and working links remain visible and keyboard accessible. | Critical | React homepage, Django settings projection and CSS | Public settings and local artwork | AT-001 · home_sections_settings_and_routes; browser layouts | Tested |
| AT-002 | Compare the public film against fixtures with reordered characters, an empty trailer list and a withdrawn film. | Critical | Stark detail and projections | Film revisions, photos, video player | AT-002 · stark_photographs_order_private_draft_and_removed_child | Verified |
| AT-002a | Given two named characters and a trailer in the live revision, when Stark opens, then each correct photo appears with its name and the trailer has a play action. | Critical | Stark detail and projections | Film revisions, photos, video player | AT-002 · stark_photographs_order_private_draft_and_removed_child | Verified |
| AT-002b | Given a newer unpublished character change, when a visitor opens /stark, then the visitor sees the previous published character list. | Critical | Stark detail and projections | Film revisions, photos, video player | AT-002 · stark_photographs_order_private_draft_and_removed_child | Verified |
| AT-003 | Verify the actual outbound URL per item and repeat against a gallery containing live, draft and hidden fixtures. | High | YouTube collection | Published social records and thumbnails | AT-003 · gallery_destinations_and_public_visibility; same_destination_separate_cards_page_stability | Verified |
| AT-003a | Given two live YouTube cards, when each is selected, then its specific YouTube destination opens. | High | YouTube collection | Published social records and thumbnails | AT-003 · gallery_destinations_and_public_visibility; same_destination_separate_cards_page_stability | Verified |
| AT-003b | Given a draft-only card and a withdrawn card alongside one live card, when the gallery is read anonymously, then only the live card is returned. | High | YouTube collection | Published social records and thumbnails | AT-003 · gallery_destinations_and_public_visibility; same_destination_separate_cards_page_stability | Verified |
| AT-004 | Verify both destination types from the same gallery and confirm a host/platform mismatch cannot reach the live page. | High | Instagram collection | Per-record provider and canonical URL | AT-004 · gallery_destinations_and_public_visibility; browser social editors | Verified |
| AT-004a | Given two Instagram cards targeting different platforms, when each is opened, then one resolves to Instagram and the other to YouTube. | High | Instagram collection | Per-record provider and canonical URL | AT-004 · gallery_destinations_and_public_visibility; browser social editors | Verified |
| AT-004b | Given a draft destination change, when the public gallery is opened before and after publication, then the link switches only after publication. | High | Instagram collection | Per-record provider and canonical URL | AT-004 · gallery_destinations_and_public_visibility; browser social editors | Verified |
| AT-005 | Read mixed, image-only and video-only projects by list and deep link. Repeat after a title change and withdrawal. | Critical | Edits collection and deep links | Ordered media, stable project ID | AT-005 · mixed_personal_project_draft_preview_and_stable_url | Verified |
| AT-005a | Given a personal project with one image and one video, when its link opens, then both appear in saved order under one shared description. | Critical | Edits collection and deep links | Ordered media, stable project ID | AT-005 · mixed_personal_project_draft_preview_and_stable_url | Verified |
| AT-005b | Given a video-only project, when the list and detail open, then the project can be selected and played without uploading a cover image. | Critical | Edits collection and deep links | Ordered media, stable project ID | AT-005 · mixed_personal_project_draft_preview_and_stable_url | Verified |
| AT-006 | Use deterministic provider fixtures for load, delay and failure, then manually check cleared public sample links on both services. | Critical | Provider URL parser and public player | Eligible third-party video and visitor activation | AT-006 · validation_canonical_and_no_external_requests; providers.test.mjs; browser player | Tested |
| AT-006a | Given separate eligible YouTube and Instagram fixtures, when the viewer activates each, then its official player renders in the page and can be played under supported conditions. | Critical | Provider URL parser and public player | Eligible third-party video and visitor activation | AT-006 · validation_canonical_and_no_external_requests; providers.test.mjs; browser player | Tested |
| AT-006b | Given a blocked embed, when it fails or shows a provider error, then the original link and other page content remain accessible. | Critical | Provider URL parser and public player | Eligible third-party video and visitor activation | AT-006 · validation_canonical_and_no_external_requests; providers.test.mjs; browser player | Tested |
| AT-007 | Inspect general and contextual links, exercise app/Web handoff, then cancel the draft and repeat with no number configured. | High | WhatsApp general and project links | Published business number and WhatsApp | AT-007 · settings_publication_whatsapp_and_fallback; browser enquiry | Tested |
| AT-007a | Given a published project title containing an ampersand, when enquiry is selected, then the editable draft contains the exact title and correct business recipient. | High | WhatsApp general and project links | Published business number and WhatsApp | AT-007 · settings_publication_whatsapp_and_fallback; browser enquiry | Tested |
| AT-007b | Given an unavailable contact setting or a cancelled handoff, when the visitor returns, then no enquiry is created and the project remains accessible. | High | WhatsApp general and project links | Published business number and WhatsApp | AT-007 · settings_publication_whatsapp_and_fallback; browser enquiry | Tested |
| AT-008 | Check successful login, generic denial, logout, expired sessions and server-side denial of direct private operations. | Critical | Owner identity, sessions and sign-out | Provisioned mailbox, database, secret | AT-008 · login_denials_session_expiry_revocation_and_logout; browser login/logout | Verified |
| AT-008a | Given the active admin’s credentials, when signing in and then out, then dashboard access succeeds before logout and fails afterward using the previous session. | Critical | Owner identity, sessions and sign-out | Provisioned mailbox, database, secret | AT-008 · login_denials_session_expiry_revocation_and_logout; browser login/logout | Verified |
| AT-008b | Given anonymous, expired or disabled access, when a private write is requested, then no content change occurs. | Critical | Owner identity, sessions and sign-out | Provisioned mailbox, database, secret | AT-008 · login_denials_session_expiry_revocation_and_logout; browser login/logout | Verified |
| AT-009 | Compare recovery responses, exercise delayed mail and double redemption, then check sessions and old credentials. | Critical | Single-use reset and delivery worker | Registered mailbox, verified SMTP sender | AT-009 · password_recovery_privacy_hash_and_atomic_double_redemption; real_starttls_smtp_transport_on_loopback | Tested |
| AT-009a | Given a valid link, when a new password is submitted, then exactly one reset succeeds and all earlier sessions and reset links are invalid. | Critical | Single-use reset and delivery worker | Registered mailbox, verified SMTP sender | AT-009 · password_recovery_privacy_hash_and_atomic_double_redemption; real_starttls_smtp_transport_on_loopback | Tested |
| AT-009b | Given an unknown email or expired token, when recovery is attempted, then the site reveals no account identity and credentials stay unchanged. | Critical | Single-use reset and delivery worker | Registered mailbox, verified SMTP sender | AT-009 · password_recovery_privacy_hash_and_atomic_double_redemption; real_starttls_smtp_transport_on_loopback | Tested |
| AT-010 | Compare preview with live output, test reload after a successful save, and exercise stale edits and cancellation. | Critical | Dashboard, revision editor and preview | Admin identity, revisions and optimistic version | AT-010 · dashboard_lists_filters_and_known_editors; keyed_racing_create_save_and_release; browser editor | Verified |
| AT-010a | Given a live item and a saved draft edit, when the admin previews it and a visitor opens its public page, then only the admin sees the edit. | Critical | Dashboard, revision editor and preview | Admin identity, revisions and optimistic version | AT-010 · dashboard_lists_filters_and_known_editors; keyed_racing_create_save_and_release; browser editor | Verified |
| AT-010b | Given two tabs with the same starting version, when the second saves after the first, then it receives a conflict and cannot overwrite the first save. | Critical | Dashboard, revision editor and preview | Admin identity, revisions and optimistic version | AT-010 · dashboard_lists_filters_and_known_editors; keyed_racing_create_save_and_release; browser editor | Verified |
| AT-011 | Exercise publish, withdraw and restore using live, private and shared images. Repeat the same transition request and check its audit outcome. | Critical | Atomic publish, withdraw and restore | Pointers, immutable revisions, live-reference check | AT-011 · shared_media_visibility_withdraw_restore_and_erasure; record_isolation_transaction_rollback_retry_window | Verified |
| AT-011a | Given a live project with a newer draft, when it is unpublished and restored, then it disappears and returns at its stable URL with the last released content. | Critical | Atomic publish, withdraw and restore | Pointers, immutable revisions, live-reference check | AT-011 · shared_media_visibility_withdraw_restore_and_erasure; record_isolation_transaction_rollback_retry_window | Verified |
| AT-011b | Given an incomplete draft or stale version, when Publish is attempted, then errors identify the problem and the previous public revision remains available. | Critical | Atomic publish, withdraw and restore | Pointers, immutable revisions, live-reference check | AT-011 · shared_media_visibility_withdraw_restore_and_erasure; record_isolation_transaction_rollback_retry_window | Verified |
| AT-012 | Create, reorder, replace and remove child rows and verify the MVP singleton through the UI and protected operations. | Critical | Stark editor, trailers and characters | Reserved film slot, photos, typed video rows | AT-012 · stark_photographs_order_private_draft_and_removed_child; browser Stark editor | Verified |
| AT-012a | Given two characters, when the admin swaps their order and replaces one photo then publishes, then the public film shows the correct order and pairing. | Critical | Stark editor, trailers and characters | Reserved film slot, photos, typed video rows | AT-012 · stark_photographs_order_private_draft_and_removed_child; browser Stark editor | Verified |
| AT-012b | Given the MVP installation, when the admin looks for film creation or requests it directly, then a second film cannot be created. | Critical | Stark editor, trailers and characters | Reserved film slot, photos, typed video rows | AT-012 · stark_photographs_order_private_draft_and_removed_child; browser Stark editor | Verified |
| AT-013 | Cover both section forms, permitted targets, invalid targets, duplicate requests and replacement thumbnails. | High | YouTube and Instagram card editors | Verified image, provider and destination | AT-013 · gallery_destinations_and_public_visibility; browser social editors | Verified |
| AT-013a | Given an Instagram card pointing to YouTube, when the admin publishes it, then its thumbnail appears in Instagram and opens the selected YouTube video. | High | YouTube and Instagram card editors | Verified image, provider and destination | AT-013 · gallery_destinations_and_public_visibility; browser social editors | Verified |
| AT-013b | Given a YouTube-section card with an Instagram URL, when Save or Publish is attempted, then the form identifies the mismatch and no invalid link goes live. | High | YouTube and Instagram card editors | Verified image, provider and destination | AT-013 · gallery_destinations_and_public_visibility; browser social editors | Verified |
| AT-014 | Author a mixed project, re-order the media, attempt an empty release and verify stable deep links after a rename. | Critical | Mixed-media project editor | Image upload, supported video URL, project payload | AT-014 · mixed_personal_project_draft_preview_and_stable_url; browser mixed project | Verified |
| AT-014a | Given an admin’s personal edit, when an image and a video are published together, then one project contains both and displays its description once. | Critical | Mixed-media project editor | Image upload, supported video URL, project payload | AT-014 · mixed_personal_project_draft_preview_and_stable_url; browser mixed project | Verified |
| AT-014b | Given a live project, when all media are removed from its draft and publication is attempted, then release fails and the live project remains intact. | Critical | Mixed-media project editor | Image upload, supported video URL, project payload | AT-014 · mixed_personal_project_draft_preview_and_stable_url; browser mixed project | Verified |
| AT-015 | Check valid images, invalid types, configured limits, interrupted uploads, private derivatives and shared-asset withdrawal. | High | Image intake, private storage and delivery | Pillow, file/S3 storage, relational references | AT-015 · asset_verification_limits_strip_metadata_and_previews; interrupted_upload_cleans_partial_files_and_can_retry | Verified |
| AT-015a | Given an uploaded draft-only photo, when its URL is requested publicly before and after authorized publication, then access changes from unavailable to available. | High | Image intake, private storage and delivery | Pillow, file/S3 storage, relational references | AT-015 · asset_verification_limits_strip_metadata_and_previews; interrupted_upload_cleans_partial_files_and_can_retry | Verified |
| AT-015b | Given a file over the configured limit or with inconsistent contents, when submitted, then the editor gets an error and no publishable image is created. | High | Image intake, private storage and delivery | Pillow, file/S3 storage, relational references | AT-015 · asset_verification_limits_strip_metadata_and_previews; interrupted_upload_cleans_partial_files_and_can_retry | Verified |
| AT-016 | Compare draft/live settings, replace the business number, remove optional copy and withdraw/restore settings. | High | About, artwork and contact editor | Singleton settings revision and release controls | AT-016 · settings_publication_whatsapp_and_fallback; browser settings | Verified |
| AT-016a | Given a new number saved privately, when viewing public contact before and after publication, then it switches only when published. | High | About, artwork and contact editor | Singleton settings revision and release controls | AT-016 · settings_publication_whatsapp_and_fallback; browser settings | Verified |
| AT-016b | Given no published biography or contact destination, when home loads, then the four cards work, empty About navigation is omitted and contact is marked unavailable. | High | About, artwork and contact editor | Singleton settings revision and release controls | AT-016 · settings_publication_whatsapp_and_fallback; browser settings | Verified |
| AT-017 | Upgrade a populated MVP installation, publish and withdraw a second film, and compare original Stark identity, revisions and URLs. | High | Later film update and discovery | Phase 2 release, stable film IDs, existing Stark | AT-017 · release_rehearsal; phase_two_populated_upgrade_and_original_routes; downgrade_stops_serving_additional_films_and_their_unique_assets | Verified |
| AT-017a | Given an upgraded deployment, when a second film is published, then it is discoverable independently and /stark still returns its original film. | High | Later film update and discovery | Phase 2 release, stable film IDs, existing Stark | AT-017 · release_rehearsal; phase_two_populated_upgrade_and_original_routes; downgrade_stops_serving_additional_films_and_their_unique_assets | Verified |
| AT-017b | Given the second film is withdrawn, when its direct URL and More films are opened, then its details disappear while Stark remains available if live. | High | Later film update and discovery | Phase 2 release, stable film IDs, existing Stark | AT-017 · release_rehearsal; phase_two_populated_upgrade_and_original_routes; downgrade_stops_serving_additional_films_and_their_unique_assets | Verified |

## J register

| Requirement ID | Requirement | Priority | Implementation area | Dependencies | Test case / evidence | Status |
|---|---|---|---|---|---|---|
| J-01 | Discover a section. First-time visitor opens home. | Critical | React homepage, Django settings projection and CSS | Public settings and local artwork | AT-001 · home_sections_settings_and_routes; browser layouts | Verified |
| J-02 | Watch or follow content. Visitor opens a film, project or gallery. | Critical | Provider URL parser and public player | Eligible third-party video and visitor activation | AT-006 · validation_canonical_and_no_external_requests; providers.test.mjs; browser player | Tested |
| J-03 | Ask about an edit. Visitor arrives through a shared project link or Contact. | High | WhatsApp general and project links | Published business number and WhatsApp | AT-007 · settings_publication_whatsapp_and_fallback; browser enquiry | Tested |
| J-04 | Start or end an admin session. Admin reaches /admin. | Critical | Owner identity, sessions and sign-out | Provisioned mailbox, database, secret | AT-008 · login_denials_session_expiry_revocation_and_logout; browser login/logout | Verified |
| J-05 | Recover access. Admin selects Forgot password. | Critical | Single-use reset and delivery worker | Registered mailbox, verified SMTP sender | AT-009 · password_recovery_privacy_hash_and_atomic_double_redemption; real_starttls_smtp_transport_on_loopback | Tested |
| J-06 | Create or revise work. Admin opens a protected editor. | Critical | Dashboard, revision editor and preview | Admin identity, revisions and optimistic version | AT-010 · dashboard_lists_filters_and_known_editors; keyed_racing_create_save_and_release; browser editor | Verified |
| J-07 | Withdraw and restore. Published item has an earlier live version and possibly a newer draft. | Critical | Atomic publish, withdraw and restore | Pointers, immutable revisions, live-reference check | AT-011 · shared_media_visibility_withdraw_restore_and_erasure; record_isolation_transaction_rollback_retry_window | Verified |
| J-08 | Add another film in Phase 2. Upgraded system contains Stark. | High | Later film update and discovery | Phase 2 release, stable film IDs, existing Stark | AT-017 · release_rehearsal; phase_two_populated_upgrade_and_original_routes; downgrade_stops_serving_additional_films_and_their_unique_assets | Verified |

## P register

| Requirement ID | Requirement | Priority | Implementation area | Dependencies | Test case / evidence | Status |
|---|---|---|---|---|---|---|
| P-01 | Home | Critical | React homepage, Django settings projection and CSS | Public settings and local artwork | AT-001 · home_sections_settings_and_routes; browser layouts | Verified |
| P-02 | Stark /stark | Critical | Stark detail and projections | Film revisions, photos, video player | AT-002 · stark_photographs_order_private_draft_and_removed_child | Verified |
| P-03 | YouTube /youtube | High | YouTube collection | Published social records and thumbnails | AT-003 · gallery_destinations_and_public_visibility; same_destination_separate_cards_page_stability | Verified |
| P-04 | Instagram /instagram | High | Instagram collection | Per-record provider and canonical URL | AT-004 · gallery_destinations_and_public_visibility; browser social editors | Verified |
| P-05 | Edits /edits | Critical | Edits collection and deep links | Ordered media, stable project ID | AT-005 · mixed_personal_project_draft_preview_and_stable_url | Verified |
| P-06 | Edit detail /edits/{id} | Critical | Edits collection and deep links | Ordered media, stable project ID | AT-005 · mixed_personal_project_draft_preview_and_stable_url | Verified |
| P-07 | Sign-in /admin/login, public entry | Critical | Owner identity, sessions and sign-out | Provisioned mailbox, database, secret | AT-008 · login_denials_session_expiry_revocation_and_logout; browser login/logout | Verified |
| P-08 | Forgot password /admin/forgot, public entry | Critical | Single-use reset and delivery worker | Registered mailbox, verified SMTP sender | AT-009 · password_recovery_privacy_hash_and_atomic_double_redemption; real_starttls_smtp_transport_on_loopback | Tested |
| P-09 | Reset /admin/reset, token holder | Critical | Single-use reset and delivery worker | Registered mailbox, verified SMTP sender | AT-009 · password_recovery_privacy_hash_and_atomic_double_redemption; real_starttls_smtp_transport_on_loopback | Tested |
| P-10 | Dashboard /admin, admin | Critical | Dashboard, revision editor and preview | Admin identity, revisions and optimistic version | AT-010 · dashboard_lists_filters_and_known_editors; keyed_racing_create_save_and_release; browser editor | Verified |
| P-11 | Content list /admin/content/{type}, admin | Critical | Dashboard, revision editor and preview | Admin identity, revisions and optimistic version | AT-010 · dashboard_lists_filters_and_known_editors; keyed_racing_create_save_and_release; browser editor | Verified |
| P-12 | Content editor /admin/content/{type}/{id} or /new, admin | Critical | Dashboard, revision editor and preview | Admin identity, revisions and optimistic version | AT-010 · dashboard_lists_filters_and_known_editors; keyed_racing_create_save_and_release; browser editor | Verified |
| P-13 | Preview /admin/preview/{id}/{revision}, admin | Critical | Dashboard, revision editor and preview | Admin identity, revisions and optimistic version | AT-010 · dashboard_lists_filters_and_known_editors; keyed_racing_create_save_and_release; browser editor | Verified |
| P-14 | Site settings /admin/settings, admin | High | About, artwork and contact editor | Singleton settings revision and release controls | AT-016 · settings_publication_whatsapp_and_fallback; browser settings | Verified |
| P-15 | More films /films, Phase 2 public | High | Later film update and discovery | Phase 2 release, stable film IDs, existing Stark | AT-017 · release_rehearsal; phase_two_populated_upgrade_and_original_routes; downgrade_stops_serving_additional_films_and_their_unique_assets | Verified |
| P-16 | Additional film /films/{id}, Phase 2 public | High | Later film update and discovery | Phase 2 release, stable film IDs, existing Stark | AT-017 · release_rehearsal; phase_two_populated_upgrade_and_original_routes; downgrade_stops_serving_additional_films_and_their_unique_assets | Verified |
| P-17 | Privacy notice /privacy, public | High | About, artwork and contact editor | Singleton settings revision and release controls | AT-016 · settings_publication_whatsapp_and_fallback; browser settings | Tested |

## E register

| Requirement ID | Requirement | Priority | Implementation area | Dependencies | Test case / evidence | Status |
|---|---|---|---|---|---|---|
| E-01 | AdminAccount. id, normalizedEmail, passwordHash, enabled boolean, credentialVersion integer, createdAt. | Critical | Owner identity, sessions and sign-out | Provisioned mailbox, database, secret | AT-008 · login_denials_session_expiry_revocation_and_logout; browser login/logout | Verified |
| E-02 | AdminSession. tokenDigest, adminId, issuedAt, lastSeenAt, expiresAt, revokedAt optional, credentialVersion. | Critical | Owner identity, sessions and sign-out | Provisioned mailbox, database, secret | AT-008 · login_denials_session_expiry_revocation_and_logout; browser login/logout | Verified |
| E-03 | ResetToken. digest, adminId, issuedAt, expiresAt, consumedAt optional. | Critical | Single-use reset and delivery worker | Registered mailbox, verified SMTP sender | AT-009 · password_recovery_privacy_hash_and_atomic_double_redemption; real_starttls_smtp_transport_on_loopback | Tested |
| E-04 | ContentRecord. id, kind, reservedKey optional, workRevId, liveRevId optional, lastPublishedRevId optional, firstPublishedAt optional, lockVersion. | Critical | Dashboard, revision editor and preview | Admin identity, revisions and optimistic version | AT-010 · dashboard_lists_filters_and_known_editors; keyed_racing_create_save_and_release; browser editor | Verified |
| E-05 | ContentRevision. id, recordId, revisionNumber, createdBy, createdAt, typed payload and ordered child references. | Critical | Atomic publish, withdraw and restore | Pointers, immutable revisions, live-reference check | AT-011 · shared_media_visibility_withdraw_restore_and_erasure; record_isolation_transaction_rollback_retry_window | Verified |
| E-06 | FilmDetails. revisionId, title, synopsis, posterAssetId optional, posterAlt when meaningful. | Critical | Stark detail and projections | Film revisions, photos, video player | AT-002 · stark_photographs_order_private_draft_and_removed_child | Verified |
| E-07 | Character. revisionId, localId, position, characterName, photoAssetId, photoAlt. | Critical | Stark editor, trailers and characters | Reserved film slot, photos, typed video rows | AT-012 · stark_photographs_order_private_draft_and_removed_child; browser Stark editor | Verified |
| E-08 | MediaEntry. revisionId, localId, position, kind image/video, assetId and alt for image, or provider, canonicalUrl and label for video. | Critical | Mixed-media project editor | Image upload, supported video URL, project payload | AT-014 · mixed_personal_project_draft_preview_and_stable_url; browser mixed project | Verified |
| E-09 | SocialDetails. revisionId, displayTitle, thumbnailAssetId, thumbnailAlt, destinationPlatform, canonicalUrl. | High | YouTube and Instagram card editors | Verified image, provider and destination | AT-013 · gallery_destinations_and_public_visibility; browser social editors | Verified |
| E-10 | EditDetails. revisionId, title, sharedDescription. | Critical | Edits collection and deep links | Ordered media, stable project ID | AT-005 · mixed_personal_project_draft_preview_and_stable_url | Verified |
| E-11 | SiteDetails. revisionId, aboutText optional, logoAssetId optional, cardAssetIds keyed by four section keys optional, publicWhatsappNumber optional. | High | About, artwork and contact editor | Singleton settings revision and release controls | AT-016 · settings_publication_whatsapp_and_fallback; browser settings | Verified |
| E-12 | ImageAsset. id, generatedStorageKey, verifiedMime, byteSize, width, height, createdBy, createdAt, state pending/ready/failed. | High | Image intake, private storage and delivery | Pillow, file/S3 storage, relational references | AT-015 · asset_verification_limits_strip_metadata_and_previews; interrupted_upload_cleans_partial_files_and_can_retry | Verified |
| E-13 | AuditEvent. id, timestamp, actorId optional for system, action, outcome, targetId optional, correlationId. | Critical | Atomic publish, withdraw and restore | Pointers, immutable revisions, live-reference check | AT-011 · shared_media_visibility_withdraw_restore_and_erasure; record_isolation_transaction_rollback_retry_window | Verified |
| E-14 | OperationReceipt. scope, operationKey, payloadFingerprint, stableTargetId optional, resultState, responseReference optional, acceptedAt. | Critical | Dashboard, revision editor and preview | Admin identity, revisions and optimistic version | AT-010 · dashboard_lists_filters_and_known_editors; keyed_racing_create_save_and_release; browser editor | Verified |
| E-15 | RemovalMarker. id, scope, opaque target/asset ID, action withdraw/erase/revoke, effectiveAt, supersededAt optional. | Critical | Atomic publish, withdraw and restore | Pointers, immutable revisions, live-reference check | AT-011 · shared_media_visibility_withdraw_restore_and_erasure; record_isolation_transaction_rollback_retry_window | Verified |
| E-16 | RecoveryMailJob. jobId, resetReference, protectedDeliveryEnvelope, attemptCount, expiresAt, state queued/sent/failed. | Critical | Single-use reset and delivery worker | Registered mailbox, verified SMTP sender | AT-009 · password_recovery_privacy_hash_and_atomic_double_redemption; real_starttls_smtp_transport_on_loopback | Tested |

## API register

| Requirement ID | Requirement | Priority | Implementation area | Dependencies | Test case / evidence | Status |
|---|---|---|---|---|---|---|
| API-01 | Home/site GET | Critical | React homepage, Django settings projection and CSS | Public settings and local artwork | AT-001 · home_sections_settings_and_routes; browser layouts | Verified |
| API-02 | Section list GET | High | YouTube collection | Published social records and thumbnails | AT-003 · gallery_destinations_and_public_visibility; same_destination_separate_cards_page_stability | Verified |
| API-03 | Detail GET | Critical | Edits collection and deep links | Ordered media, stable project ID | AT-005 · mixed_personal_project_draft_preview_and_stable_url | Verified |
| API-04 | Display asset GET | High | Image intake, private storage and delivery | Pillow, file/S3 storage, relational references | AT-015 · asset_verification_limits_strip_metadata_and_previews; interrupted_upload_cleans_partial_files_and_can_retry | Verified |
| API-05 | Sign-in POST | Critical | Owner identity, sessions and sign-out | Provisioned mailbox, database, secret | AT-008 · login_denials_session_expiry_revocation_and_logout; browser login/logout | Verified |
| API-06 | Sign-out POST | Critical | Owner identity, sessions and sign-out | Provisioned mailbox, database, secret | AT-008 · login_denials_session_expiry_revocation_and_logout; browser login/logout | Verified |
| API-07 | Request reset POST | Critical | Single-use reset and delivery worker | Registered mailbox, verified SMTP sender | AT-009 · password_recovery_privacy_hash_and_atomic_double_redemption; real_starttls_smtp_transport_on_loopback | Tested |
| API-08 | Complete reset POST | Critical | Single-use reset and delivery worker | Registered mailbox, verified SMTP sender | AT-009 · password_recovery_privacy_hash_and_atomic_double_redemption; real_starttls_smtp_transport_on_loopback | Tested |
| API-09 | Inventory GET | Critical | Dashboard, revision editor and preview | Admin identity, revisions and optimistic version | AT-010 · dashboard_lists_filters_and_known_editors; keyed_racing_create_save_and_release; browser editor | Verified |
| API-10 | Create draft POST | Critical | Dashboard, revision editor and preview | Admin identity, revisions and optimistic version | AT-010 · dashboard_lists_filters_and_known_editors; keyed_racing_create_save_and_release; browser editor | Verified |
| API-11 | Save draft PUT | Critical | Dashboard, revision editor and preview | Admin identity, revisions and optimistic version | AT-010 · dashboard_lists_filters_and_known_editors; keyed_racing_create_save_and_release; browser editor | Verified |
| API-12 | Preview GET | Critical | Dashboard, revision editor and preview | Admin identity, revisions and optimistic version | AT-010 · dashboard_lists_filters_and_known_editors; keyed_racing_create_save_and_release; browser editor | Verified |
| API-13 | Publish POST | Critical | Atomic publish, withdraw and restore | Pointers, immutable revisions, live-reference check | AT-011 · shared_media_visibility_withdraw_restore_and_erasure; record_isolation_transaction_rollback_retry_window | Verified |
| API-14 | Unpublish POST | Critical | Atomic publish, withdraw and restore | Pointers, immutable revisions, live-reference check | AT-011 · shared_media_visibility_withdraw_restore_and_erasure; record_isolation_transaction_rollback_retry_window | Verified |
| API-15 | Restore POST | Critical | Atomic publish, withdraw and restore | Pointers, immutable revisions, live-reference check | AT-011 · shared_media_visibility_withdraw_restore_and_erasure; record_isolation_transaction_rollback_retry_window | Verified |
| API-16 | Upload image POST | High | Image intake, private storage and delivery | Pillow, file/S3 storage, relational references | AT-015 · asset_verification_limits_strip_metadata_and_previews; interrupted_upload_cleans_partial_files_and_can_retry | Verified |
| API-17 | Upload status GET | High | Image intake, private storage and delivery | Pillow, file/S3 storage, relational references | AT-015 · asset_verification_limits_strip_metadata_and_previews; interrupted_upload_cleans_partial_files_and_can_retry | Verified |

## BR register

| Requirement ID | Requirement | Priority | Implementation area | Dependencies | Test case / evidence | Status |
|---|---|---|---|---|---|---|
| BR-01 | Public visibility, confirmed 2A | Critical | Atomic publish, withdraw and restore | Pointers, immutable revisions, live-reference check | AT-011 · shared_media_visibility_withdraw_restore_and_erasure; record_isolation_transaction_rollback_retry_window | Verified |
| BR-02 | Four destinations, confirmed brief | Critical | React homepage, Django settings projection and CSS | Public settings and local artwork | AT-001 · home_sections_settings_and_routes; browser layouts | Verified |
| BR-03 | Fixed film, confirmed 1B | Critical | Stark editor, trailers and characters | Reserved film slot, photos, typed video rows | AT-012 · stark_photographs_order_private_draft_and_removed_child; browser Stark editor | Verified |
| BR-04 | Social targets, confirmed interview | High | Instagram collection | Per-record provider and canonical URL | AT-004 · gallery_destinations_and_public_visibility; browser social editors | Verified |
| BR-05 | Project grouping, confirmed interview | Critical | Edits collection and deep links | Ordered media, stable project ID | AT-005 · mixed_personal_project_draft_preview_and_stable_url | Verified |
| BR-06 | Playback and input, confirmed interview | Critical | Provider URL parser and public player | Eligible third-party video and visitor activation | AT-006 · validation_canonical_and_no_external_requests; providers.test.mjs; browser player | Tested |
| BR-07 | Enquiry channel, confirmed interview | High | WhatsApp general and project links | Published business number and WhatsApp | AT-007 · settings_publication_whatsapp_and_fallback; browser enquiry | Tested |
| BR-08 | Editorial authority, confirmed interview/3B | Critical | Owner identity, sessions and sign-out | Provisioned mailbox, database, secret | AT-008 · login_denials_session_expiry_revocation_and_logout; browser login/logout | Verified |
| BR-09 | Order and duplicates, proposed | High | YouTube and Instagram card editors | Verified image, provider and destination | AT-013 · gallery_destinations_and_public_visibility; browser social editors | Verified |
| BR-10 | Release consistency, confirmed 2A / derived | Critical | Atomic publish, withdraw and restore | Pointers, immutable revisions, live-reference check | AT-011 · shared_media_visibility_withdraw_restore_and_erasure; record_isolation_transaction_rollback_retry_window | Verified |
| BR-11 | Rights and removal, confirmed 4A / derived | High | Image intake, private storage and delivery | Pillow, file/S3 storage, relational references | AT-015 · asset_verification_limits_strip_metadata_and_previews; interrupted_upload_cleans_partial_files_and_can_retry | Tested |
| BR-12 | Private data, proposed | High | WhatsApp general and project links | Published business number and WhatsApp | AT-007 · settings_publication_whatsapp_and_fallback; browser enquiry | Tested |
| BR-13 | Presentation, confirmed 5A / proposed details | Critical | React homepage, Django settings projection and CSS | Public settings and local artwork | AT-001 · home_sections_settings_and_routes; browser layouts | Verified |
| BR-14 | Later films, confirmed later capability / proposed navigation | High | Later film update and discovery | Phase 2 release, stable film IDs, existing Stark | AT-017 · release_rehearsal; phase_two_populated_upgrade_and_original_routes; downgrade_stops_serving_additional_films_and_their_unique_assets | Verified |

## S register

| Requirement ID | Requirement | Priority | Implementation area | Dependencies | Test case / evidence | Status |
|---|---|---|---|---|---|---|
| S-01 | Authentication and passwords | High | Identity | Argon2id and sole admin | password_recovery_privacy_hash_and_atomic_double_redemption | Verified |
| S-02 | Authorization and private content | High | Authorization | Session, protected revisions and assets | private_endpoints_require_role_csrf_and_validation | Verified |
| S-03 | Sessions | High | Session security | Idle/absolute timeout and credential epoch | login_denials_session_expiry_revocation_and_logout | Verified |
| S-04 | Account recovery | High | Recovery | Mail, single-use token and revocation | password_recovery_privacy_hash_and_atomic_double_redemption | Tested |
| S-05 | Requests and persistence | High | Input and persistence | Strict schemas and bound queries | client_content_escaping_and_unicode_validation; record_isolation_transaction_rollback_retry_window | Verified |
| S-06 | Image handling | High | Upload protection | Actual decoding and image limits | asset_verification_limits_strip_metadata_and_previews | Verified |
| S-07 | Links and embeds | High | Safe external links | Provider and resource allowlist | validation_canonical_and_no_external_requests; providers.test.mjs | Verified |
| S-08 | Throttling | High | Abuse controls | Quota buckets and reader limits | rate_limits_and_expired_storage_cleaned; unversioned_scripts_revalidate_and_quota_rejects_before_store | Verified |
| S-09 | Secrets and audit | High | Keys, transport and audit | TLS, secret manager and operator policies | production_cookies_and_configuration; observability_and_openapi | Tested |
| S-10 | Visitor privacy | High | Privacy controls | Approved notice and optional aggregate switch | optional_analytics_closed_schema_and_reporting | Tested |
| S-11 | Retention and removal | High | Retention and removal | Daily cleanup, independent current ledger, owner retention policy | rate_limits_and_expired_storage_cleaned; reviewed_restore_copy_and_stale_ledger_refusal | Tested |
| S-12 | Administrative recovery and access | High | Offline admin control | Verified operator and recovery mailbox | login_denials_session_expiry_revocation_and_logout; CLI lifecycle | Tested |

## NT register

| Requirement ID | Requirement | Priority | Implementation area | Dependencies | Test case / evidence | Status |
|---|---|---|---|---|---|---|
| NT-01 | Eligible reset request | High | Recovery email | Verified production mailbox | real_starttls_smtp_transport_on_loopback; reset_expiration_retry_and_log_redaction | Tested |
| NT-02 | Editorial action | High | In-app feedback | Draft/visibility workflows | browser-local.json | Verified |
| NT-03 | Operational incident | High | Operational incidents | Operator alert sink | monitor_three_failures_then_recovery | Tested |

## M register

| Requirement ID | Requirement | Priority | Implementation area | Dependencies | Test case / evidence | Status |
|---|---|---|---|---|---|---|
| M-01 | Section choices | High | Optional section selections | Approved aggregate setting | optional_analytics_closed_schema_and_reporting | Tested |
| M-02 | Social handoffs | High | Optional social clicks | Fixed section/provider dimensions | optional_analytics_closed_schema_and_reporting | Tested |
| M-03 | Video activations | High | Optional play requests | Visitor click and approved setting | optional_analytics_closed_schema_and_reporting | Tested |
| M-04 | Project enquiry intent | High | Optional enquiry intent | Project views and click aggregates | optional_analytics_closed_schema_and_reporting | Tested |
| M-05 | Operational failure rate | High | Operational failures | Redacted daily operation counters | observability_and_openapi; real_starttls_smtp_transport_on_loopback | Verified |

## NF register

| Requirement ID | Requirement | Priority | Implementation area | Dependencies | Test case / evidence | Status |
|---|---|---|---|---|---|---|
| NF-01 | Performance | High | Responsive artwork, mobile performance | Mid-tier profile and five cold observations | desktop-local.json (desktop only), phone timing pending in browser_ci --mobile | Tested |
| NF-02 | Scalability | High | Public load and pagination | 20 concurrent clients, 250 published items | performance.json | Verified |
| NF-03 | Availability | High | Health and alerting | External scheduler and assigned alert channel | monitor_three_failures_then_recovery | Tested |
| NF-04 | Reliability | High | Write reliability | Transactions, receipts and version checks | keyed_racing_create_save_and_release | Verified |
| NF-05 | Accessibility | High | Accessible interaction | Assistive technology and cleared video captions | browser-local.json; manual VT-04 | Tested |
| NF-06 | Compatibility | High | Browser compatibility | Target browsers and real mobile devices | browser-local.json; browser_ci | Tested |
| NF-07 | Maintainability | High | Operational instructions | Portable source and runbooks | clean extraction smoke; TEST_REPORT | Verified |
| NF-08 | Observability | High | Operational diagnostics | Restricted logs, monitoring destination | observability_and_openapi; reset_expiration_retry_and_log_redaction | Tested |
| NF-09 | Backup/recovery | High | Recovery objectives | Independent backup, key and ledger | backup_replays_withdrawals_shared_media_erasure_and_quarantine | Tested |
| NF-10 | Language and text | High | Unicode UI and content | Code point limits and UTF-8 encoding | client_content_escaping_and_unicode_validation; browser enquiry | Verified |

## EC register

| Requirement ID | Requirement | Priority | Implementation area | Dependencies | Test case / evidence | Status |
|---|---|---|---|---|---|---|
| EC-01 | Section has no released items | Critical | React homepage, Django settings projection and CSS | Public settings and local artwork | AT-001 · home_sections_settings_and_routes; browser layouts | Verified |
| EC-02 | Draft has missing required fields | Critical | Mixed-media project editor | Image upload, supported video URL, project payload | AT-014 · mixed_personal_project_draft_preview_and_stable_url; browser mixed project | Verified |
| EC-03 | Invalid destination or mismatched provider | High | YouTube and Instagram card editors | Verified image, provider and destination | AT-013 · gallery_destinations_and_public_visibility; browser social editors | Verified |
| EC-04 | Provider outage, disabled embed or private post | Critical | Provider URL parser and public player | Eligible third-party video and visitor activation | AT-006 · validation_canonical_and_no_external_requests; providers.test.mjs; browser player | Tested |
| EC-05 | No WhatsApp destination or visitor cancels | High | WhatsApp general and project links | Published business number and WhatsApp | AT-007 · settings_publication_whatsapp_and_fallback; browser enquiry | Tested |
| EC-06 | Anonymous private request or expired session | Critical | Owner identity, sessions and sign-out | Provisioned mailbox, database, secret | AT-008 · login_denials_session_expiry_revocation_and_logout; browser login/logout | Verified |
| EC-07 | Duplicate submit / lost network reply | Critical | Dashboard, revision editor and preview | Admin identity, revisions and optimistic version | AT-010 · dashboard_lists_filters_and_known_editors; keyed_racing_create_save_and_release; browser editor | Verified |
| EC-08 | Concurrent edits or stale preview | Critical | Dashboard, revision editor and preview | Admin identity, revisions and optimistic version | AT-010 · dashboard_lists_filters_and_known_editors; keyed_racing_create_save_and_release; browser editor | Verified |
| EC-09 | Large, corrupt, unsupported or interrupted upload | High | Image intake, private storage and delivery | Pillow, file/S3 storage, relational references | AT-015 · asset_verification_limits_strip_metadata_and_previews; interrupted_upload_cleans_partial_files_and_can_retry | Verified |
| EC-10 | Withdrawal, broken link or shared image | Critical | Atomic publish, withdraw and restore | Pointers, immutable revisions, live-reference check | AT-011 · shared_media_visibility_withdraw_restore_and_erasure; record_isolation_transaction_rollback_retry_window | Verified |
| EC-11 | Reset mail delayed, token expired or reused | Critical | Single-use reset and delivery worker | Registered mailbox, verified SMTP sender | AT-009 · password_recovery_privacy_hash_and_atomic_double_redemption; real_starttls_smtp_transport_on_loopback | Tested |
| EC-12 | Release or storage failure mid-operation | Critical | Atomic publish, withdraw and restore | Pointers, immutable revisions, live-reference check | AT-011 · shared_media_visibility_withdraw_restore_and_erasure; record_isolation_transaction_rollback_retry_window | Verified |
| EC-13 | Last admin loses mailbox access | Critical | Owner identity, sessions and sign-out | Provisioned mailbox, database, secret | AT-008 · login_denials_session_expiry_revocation_and_logout; browser login/logout | Tested |
| EC-14 | Withdrawal followed by disaster restore | Critical | Atomic publish, withdraw and restore | Pointers, immutable revisions, live-reference check | AT-011 · shared_media_visibility_withdraw_restore_and_erasure; record_isolation_transaction_rollback_retry_window | Verified |
| EC-15 | Phase 2 item hidden or last extra film removed | High | Later film update and discovery | Phase 2 release, stable film IDs, existing Stark | AT-017 · release_rehearsal; phase_two_populated_upgrade_and_original_routes; downgrade_stops_serving_additional_films_and_their_unique_assets | Verified |

## VT register

| Requirement ID | Requirement | Priority | Implementation area | Dependencies | Test case / evidence | Status |
|---|---|---|---|---|---|---|
| VT-01 | Integration / permission / public reads | High | Permission and public views | Private fixtures, public projections | test_portfolio.py; test_identity_ops.py | Verified |
| VT-02 | Security / API / unit | High | Defensive API checks | Identity, data validation and transport | test_identity_ops.py; test_adapters.py; providers.test.mjs | Tested |
| VT-03 | API / concurrency / reliability | High | Concurrency and consistency | Independent database transactions | keyed_racing_create_save_and_release; interrupted_upload_cleans_partial_files_and_can_retry | Verified |
| VT-04 | UI / accessibility / compatibility | High | UI and accessibility | Browsers, devices and assistive technology | browser-local.json; browser_ci.py; manual acceptance | Tested |
| VT-05 | Privacy / analytics / removal | High | Privacy, metrics and erasure | Synthetic events and removal fixtures | optional_analytics_closed_schema_and_reporting; backup/restore tests | Tested |
| VT-06 | Operations / recovery / migration | High | Operational recovery | Independent backup and later removal ledger | reviewed_restore_copy_and_stale_ledger_refusal; populated upgrade check | Tested |
| VT-07 | Performance / load | High | Performance | Network, mobile and load profiles | performance.json; desktop-local.json (desktop only), phone timing pending in browser_ci --mobile | Tested |
| VT-08 | Operational integration / regression | High | Operational integration | Operators and live external services | test_system.py; test_adapters.py; deployment rehearsal pending | Tested |

## OP register

| Requirement ID | Requirement | Priority | Implementation area | Dependencies | Test case / evidence | Status |
|---|---|---|---|---|---|---|
| OP-01 | Environments | High | Environment configuration | Staging/hosting decision | production_cookies_and_configuration; clean extraction smoke | Tested |
| OP-02 | Configuration | High | Environment settings | Secret manager, approved privacy file | production_cookies_and_configuration | Tested |
| OP-03 | Build and deployment | High | Build and CI | CI runner, Docker and dependency audit | verify.yml; local code checks | Implemented |
| OP-04 | Migrations | High | Migrations and release | Ledger, backup and populated data | phase_two_populated_upgrade_and_original_routes; reviewed_restore_copy_and_stale_ledger_refusal | Tested |
| OP-05 | Monitoring and error response | High | Monitoring | Operator route and recording system | monitor_three_failures_then_recovery; observability_and_openapi | Tested |
| OP-06 | Backup and restore | High | Backups and restore | Independent storage, current ledger and key | backup_replays_withdrawals_shared_media_erasure_and_quarantine; reviewed_restore_copy_and_stale_ledger_refusal | Tested |
| OP-07 | Rollback and maintenance | High | Maintenance and rollback | Known-good MVP release and rehearsal | downgrade_stops_serving_additional_films_and_their_unique_assets; maintenance_snapshot_and_independent_ledger | Tested |
| OP-08 | Verified permanent removal | High | Permanent removal | Verified owner scope and operator | shared_media_visibility_withdraw_restore_and_erasure; restore rehearsal | Tested |

## DEC register

| Requirement ID | Requirement | Priority | Implementation area | Dependencies | Test case / evidence | Status |
|---|---|---|---|---|---|---|
| DEC-01 | How should enquiries start? | High | WhatsApp general and project links | Published business number and WhatsApp | Owner selection · PRD §24; AT-007 · settings_publication_whatsapp_and_fallback; browser enquiry | Verified |
| DEC-02 | Who signs in? | Critical | Owner identity, sessions and sign-out | Provisioned mailbox, database, secret | Owner selection · PRD §24; AT-008 · login_denials_session_expiry_revocation_and_logout; browser login/logout | Verified |
| DEC-03 | Where may Instagram cards send visitors? | High | Instagram collection | Per-record provider and canonical URL | Owner selection · PRD §24; AT-004 · gallery_destinations_and_public_visibility; browser social editors | Verified |
| DEC-04 | What is Stark and when can more films be added? | High | Later film update and discovery | Phase 2 release, stable film IDs, existing Stark | Owner selection · PRD §24; AT-017 · release_rehearsal; phase_two_populated_upgrade_and_original_routes; downgrade_stops_serving_additional_films_and_their_unique_assets | Verified |
| DEC-05 | What is an edit? | Critical | Edits collection and deep links | Ordered media, stable project ID | Owner selection · PRD §24; AT-005 · mixed_personal_project_draft_preview_and_stable_url | Verified |
| DEC-06 | How are trailers and project videos supplied? | Critical | Provider URL parser and public player | Eligible third-party video and visitor activation | Owner selection · PRD §24; AT-006 · validation_canonical_and_no_external_requests; providers.test.mjs; browser player | Verified |
| DEC-07 | What is the publication workflow? | Critical | Atomic publish, withdraw and restore | Pointers, immutable revisions, live-reference check | Owner selection · PRD §24; AT-011 · shared_media_visibility_withdraw_restore_and_erasure; record_isolation_transaction_rollback_retry_window | Verified |
| DEC-08 | What is the admin sign-in and recovery method? | Critical | Single-use reset and delivery worker | Registered mailbox, verified SMTP sender | Owner selection · PRD §24; AT-009 · password_recovery_privacy_hash_and_atomic_double_redemption; real_starttls_smtp_transport_on_loopback | Verified |
| DEC-09 | How is rights permission handled? | High | Image intake, private storage and delivery | Pillow, file/S3 storage, relational references | Owner selection · PRD §24; AT-015 · asset_verification_limits_strip_metadata_and_previews; interrupted_upload_cleans_partial_files_and_can_retry | Verified |
| DEC-10 | Which visual reference governs? | Critical | React homepage, Django settings projection and CSS | Public settings and local artwork | Owner selection · PRD §24; AT-001 · home_sections_settings_and_routes; browser layouts | Verified |

## AS register

| Requirement ID | Requirement | Priority | Implementation area | Dependencies | Test case / evidence | Status |
|---|---|---|---|---|---|---|
| AS-01 | One site owner operates one preprovisioned admin identity. The owner confirmed the admin role as the only sign-in role. | High | Product assumptions | Owner review of the launch configuration | PRD §19 and §24; owner acceptance | Implemented |
| AS-02 | English public/admin copy, primarily visual content, Unicode names supported. No operating language specified. | High | Product assumptions | Owner review of the launch configuration | PRD §19 and §24; owner acceptance | Implemented |
| AS-03 | Admin supplies images/thumbnails directly and has a public-facing business WhatsApp number. | High | Product assumptions | Owner review of the launch configuration | PRD §19 and §24; owner acceptance | Implemented |
| AS-04 | Four fixed home cards, optional About copy, private admin entry, first-image project covers and stable list sorting suit the initial catalogue. | High | Product assumptions | Owner review of the launch configuration | PRD §19 and §24; owner acceptance | Implemented |
| AS-05 | Public-ready inputs can use eligible provider embeds. External rights are cleared by the admin, per decision 4A. | High | Product assumptions | Owner review of the launch configuration | PRD §19 and §24; owner acceptance | Implemented |

## CON register

| Requirement ID | Requirement | Priority | Implementation area | Dependencies | Test case / evidence | Status |
|---|---|---|---|---|---|---|
| CON-01 | Personal social-marketing site. Public browsing, admin-only sign-in, WhatsApp enquiries and two external video providers are confirmed. | High | Release scope | Owner's product and visual choices | PRD §19; browser and release checks | Verified |
| CON-02 | Owner selected Stark-only launch and deferred additional-film creation. | High | Release scope | Owner's product and visual choices | PRD §19; browser and release checks | Verified |
| CON-03 | First circular-monogram visual reference selected. Actual artwork, copy and usage permissions are separate launch inputs. | High | Release scope | Owner's product and visual choices | PRD §19; browser and release checks | Verified |
| CON-04 | No required stack, hosting vendor, budget, traffic forecast or delivery date supplied. | High | Release scope | Owner's product and visual choices | PRD §19; browser and release checks | Verified |

## DEP register

| Requirement ID | Requirement | Priority | Implementation area | Dependencies | Test case / evidence | Status |
|---|---|---|---|---|---|---|
| DEP-01 | Owner-controlled brand artwork, film text, trailer, character photos, thumbnail/link pairs, project media and public number. | High | External dependency | Owner or service provider | PRD §19 and release checklist | Blocked |
| DEP-02 | Eligible YouTube and Instagram sources and provider availability/policies. External provider plus content owner. | High | External dependency | Owner or service provider | PRD §19 and release checklist | Blocked |
| DEP-03 | Verified admin mailbox and transactional sender. Operator and owner. | High | External dependency | Owner or service provider | PRD §19 and release checklist | Blocked |
| DEP-04 | Domain/TLS, application runtime, private storage, data store, secrets, backups and monitoring. Assigned operator pending. | High | External dependency | Owner or service provider | PRD §19 and release checklist | Blocked |
| DEP-05 | Owner decision on launch market/privacy wording, retention, capacity and budget. | High | External dependency | Owner or service provider | PRD §19 and release checklist | Blocked |

## RK register

| Requirement ID | Requirement | Priority | Implementation area | Dependencies | Test case / evidence | Status |
|---|---|---|---|---|---|---|
| RK-01 | An external video becomes restricted | High | Risk mitigation | Assigned owner/operator and environment | PRD §20; SECURITY.md and OPERATIONS.md | Implemented |
| RK-02 | A private draft or withdrawn photo appears publicly | High | Risk mitigation | Assigned owner/operator and environment | PRD §20; SECURITY.md and OPERATIONS.md | Implemented |
| RK-03 | Sole admin loses access | High | Risk mitigation | Assigned owner/operator and environment | PRD §20; SECURITY.md and OPERATIONS.md | Implemented |
| RK-04 | Rights to client media or portraits are withdrawn | High | Risk mitigation | Assigned owner/operator and environment | PRD §20; SECURITY.md and OPERATIONS.md | Implemented |
| RK-05 | Contact number changes or is unsuitable for publication | High | Risk mitigation | Assigned owner/operator and environment | PRD §20; SECURITY.md and OPERATIONS.md | Implemented |
| RK-06 | Media traffic or storage exceeds budget | High | Risk mitigation | Assigned owner/operator and environment | PRD §20; SECURITY.md and OPERATIONS.md | Implemented |
| RK-07 | A deployment or migration loses editorial history | High | Risk mitigation | Assigned owner/operator and environment | PRD §20; SECURITY.md and OPERATIONS.md | Implemented |
| RK-08 | Click metrics are interpreted as completed client enquiries | High | Risk mitigation | Assigned owner/operator and environment | PRD §20; SECURITY.md and OPERATIONS.md | Implemented |
| RK-09 | Mockup artwork is mistaken for approved production content | High | Risk mitigation | Assigned owner/operator and environment | PRD §20; SECURITY.md and OPERATIONS.md | Implemented |
| RK-10 | Production privacy or retention decisions are unresolved | High | Risk mitigation | Assigned owner/operator and environment | PRD §20; SECURITY.md and OPERATIONS.md | Implemented |

## OQ register

| Requirement ID | Requirement | Priority | Implementation area | Dependencies | Test case / evidence | Status |
|---|---|---|---|---|---|---|
| OQ-01 | Which exact logo, card artwork, About copy, film details, photos, public video URLs and project examples are cleared for publication? | High | Open decision | Owner or deployment operator | PRD §24; DELIVERY.md acceptance gates | Blocked |
| OQ-02 | Which business WhatsApp destination and verified admin mailbox should production use? | High | Open decision | Owner or deployment operator | PRD §24; DELIVERY.md acceptance gates | Blocked |
| OQ-03 | Which launch markets, privacy wording, retention periods and applicable provider-consent choices govern? | High | Open decision | Owner or deployment operator | PRD §24; DELIVERY.md acceptance gates | Blocked |
| OQ-04 | What hosting budget, region, traffic profile, service targets, sender, storage and recovery owner are available? | High | Open decision | Owner or deployment operator | PRD §24; DELIVERY.md acceptance gates | Blocked |
| OQ-05 | Are the proposed About anchor, contact placement, media limits, supported URL forms, stable ordering, cover/empty states, text length and page sizes suitable? | Medium | Open decision | Owner or deployment operator | PRD §24; DELIVERY.md acceptance gates | Blocked |
| OQ-06 | Should optional aggregate public metrics ever be activated, and who can see them? | Medium | Open decision | Owner or deployment operator | PRD §24; DELIVERY.md acceptance gates | Blocked |
| OQ-07 | Where should additional films be discovered and when will the later update ship? | Medium | Open decision | Owner or deployment operator | PRD §24; DELIVERY.md acceptance gates | Blocked |
| OQ-08 | Who performs operational acceptance and formally approves the production release? | High | Open decision | Owner or deployment operator | PRD §24; DELIVERY.md acceptance gates | Blocked |
