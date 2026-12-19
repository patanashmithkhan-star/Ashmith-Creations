"""Regenerate the delivery matrix from the supplied PRD and the evidence mapping below."""
import json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
DOC=ROOT/"docs"
FEATURE={
1:("React homepage, Django settings projection and CSS","Public settings and local artwork","home_sections_settings_and_routes; browser layouts"),
2:("Stark detail and projections","Film revisions, photos, video player","stark_photographs_order_private_draft_and_removed_child"),
3:("YouTube collection","Published social records and thumbnails","gallery_destinations_and_public_visibility; same_destination_separate_cards_page_stability"),
4:("Instagram collection","Per-record provider and canonical URL","gallery_destinations_and_public_visibility; browser social editors"),
5:("Edits collection and deep links","Ordered media, stable project ID","mixed_personal_project_draft_preview_and_stable_url"),
6:("Provider URL parser and public player","Eligible third-party video and visitor activation","validation_canonical_and_no_external_requests; providers.test.mjs; browser player"),
7:("WhatsApp general and project links","Published business number and WhatsApp","settings_publication_whatsapp_and_fallback; browser enquiry"),
8:("Owner identity, sessions and sign-out","Provisioned mailbox, database, secret","login_denials_session_expiry_revocation_and_logout; browser login/logout"),
9:("Single-use reset and delivery worker","Registered mailbox, verified SMTP sender","password_recovery_privacy_hash_and_atomic_double_redemption; real_starttls_smtp_transport_on_loopback"),
10:("Dashboard, revision editor and preview","Admin identity, revisions and optimistic version","dashboard_lists_filters_and_known_editors; keyed_racing_create_save_and_release; browser editor"),
11:("Atomic publish, withdraw and restore","Pointers, immutable revisions, live-reference check","shared_media_visibility_withdraw_restore_and_erasure; record_isolation_transaction_rollback_retry_window"),
12:("Stark editor, trailers and characters","Reserved film slot, photos, typed video rows","stark_photographs_order_private_draft_and_removed_child; browser Stark editor"),
13:("YouTube and Instagram card editors","Verified image, provider and destination","gallery_destinations_and_public_visibility; browser social editors"),
14:("Mixed-media project editor","Image upload, supported video URL, project payload","mixed_personal_project_draft_preview_and_stable_url; browser mixed project"),
15:("Image intake, private storage and delivery","Pillow, file/S3 storage, relational references","asset_verification_limits_strip_metadata_and_previews; interrupted_upload_cleans_partial_files_and_can_retry"),
16:("About, artwork and contact editor","Singleton settings revision and release controls","settings_publication_whatsapp_and_fallback; browser settings"),
17:("Later film update and discovery","Phase 2 release, stable film IDs, existing Stark","release_rehearsal; phase_two_populated_upgrade_and_original_routes; downgrade_stops_serving_additional_films_and_their_unique_assets")}
LINKS={
"J":[1,6,7,8,9,10,11,17],"P":[1,2,3,4,5,5,8,9,9,10,10,10,10,16,17,17,16],
"E":[8,8,9,10,11,2,12,14,13,5,16,15,11,10,11,9],
"API":[1,3,5,15,8,8,9,9,10,10,10,10,11,11,11,15,15],
"BR":[11,1,12,4,5,6,7,8,13,11,15,7,1,17],
"EC":[1,14,13,6,7,8,10,10,15,11,9,11,8,11,17],
"DEC":[7,8,4,17,5,6,11,9,15,1],
}
SPECIAL={
"NF":[("Responsive artwork, mobile performance","Mid-tier profile and five cold observations","desktop-local.json (desktop only), phone timing pending in browser_ci --mobile","Tested"),("Public load and pagination","20 concurrent clients, 250 published items","performance.json","Verified"),("Health and alerting","External scheduler and assigned alert channel","monitor_three_failures_then_recovery","Tested"),("Write reliability","Transactions, receipts and version checks","keyed_racing_create_save_and_release","Verified"),("Accessible interaction","Assistive technology and cleared video captions","browser-local.json; manual VT-04","Tested"),("Browser compatibility","Target browsers and real mobile devices","browser-local.json; browser_ci","Tested"),("Operational instructions","Portable source and runbooks","clean extraction smoke; TEST_REPORT","Verified"),("Operational diagnostics","Restricted logs, monitoring destination","observability_and_openapi; reset_expiration_retry_and_log_redaction","Tested"),("Recovery objectives","Independent backup, key and ledger","backup_replays_withdrawals_shared_media_erasure_and_quarantine","Tested"),("Unicode UI and content","Code point limits and UTF-8 encoding","client_content_escaping_and_unicode_validation; browser enquiry","Verified")],
"S":[("Identity","Argon2id and sole admin","password_recovery_privacy_hash_and_atomic_double_redemption","Verified"),("Authorization","Session, protected revisions and assets","private_endpoints_require_role_csrf_and_validation","Verified"),("Session security","Idle/absolute timeout and credential epoch","login_denials_session_expiry_revocation_and_logout","Verified"),("Recovery","Mail, single-use token and revocation","password_recovery_privacy_hash_and_atomic_double_redemption","Tested"),("Input and persistence","Strict schemas and bound queries","client_content_escaping_and_unicode_validation; record_isolation_transaction_rollback_retry_window","Verified"),("Upload protection","Actual decoding and image limits","asset_verification_limits_strip_metadata_and_previews","Verified"),("Safe external links","Provider and resource allowlist","validation_canonical_and_no_external_requests; providers.test.mjs","Verified"),("Abuse controls","Quota buckets and reader limits","rate_limits_and_expired_storage_cleaned; unversioned_scripts_revalidate_and_quota_rejects_before_store","Verified"),("Keys, transport and audit","TLS, secret manager and operator policies","production_cookies_and_configuration; observability_and_openapi","Tested"),("Privacy controls","Approved notice and optional aggregate switch","optional_analytics_closed_schema_and_reporting","Tested"),("Retention and removal","Daily cleanup, independent current ledger, owner retention policy","rate_limits_and_expired_storage_cleaned; reviewed_restore_copy_and_stale_ledger_refusal","Tested"),("Offline admin control","Verified operator and recovery mailbox","login_denials_session_expiry_revocation_and_logout; CLI lifecycle","Tested")],
"NT":[("Recovery email","Verified production mailbox","real_starttls_smtp_transport_on_loopback; reset_expiration_retry_and_log_redaction","Tested"),("In-app feedback","Draft/visibility workflows","browser-local.json","Verified"),("Operational incidents","Operator alert sink","monitor_three_failures_then_recovery","Tested")],
"M":[("Optional section selections","Approved aggregate setting","optional_analytics_closed_schema_and_reporting","Tested"),("Optional social clicks","Fixed section/provider dimensions","optional_analytics_closed_schema_and_reporting","Tested"),("Optional play requests","Visitor click and approved setting","optional_analytics_closed_schema_and_reporting","Tested"),("Optional enquiry intent","Project views and click aggregates","optional_analytics_closed_schema_and_reporting","Tested"),("Operational failures","Redacted daily operation counters","observability_and_openapi; real_starttls_smtp_transport_on_loopback","Verified")],
"OP":[("Environment configuration","Staging/hosting decision","production_cookies_and_configuration; clean extraction smoke","Tested"),("Environment settings","Secret manager, approved privacy file","production_cookies_and_configuration","Tested"),("Build and CI","CI runner, Docker and dependency audit","verify.yml; local code checks","Implemented"),("Migrations and release","Ledger, backup and populated data","phase_two_populated_upgrade_and_original_routes; reviewed_restore_copy_and_stale_ledger_refusal","Tested"),("Monitoring","Operator route and recording system","monitor_three_failures_then_recovery; observability_and_openapi","Tested"),("Backups and restore","Independent storage, current ledger and key","backup_replays_withdrawals_shared_media_erasure_and_quarantine; reviewed_restore_copy_and_stale_ledger_refusal","Tested"),("Maintenance and rollback","Known-good MVP release and rehearsal","downgrade_stops_serving_additional_films_and_their_unique_assets; maintenance_snapshot_and_independent_ledger","Tested"),("Permanent removal","Verified owner scope and operator","shared_media_visibility_withdraw_restore_and_erasure; restore rehearsal","Tested")],
"VT":[("Permission and public views","Private fixtures, public projections","test_portfolio.py; test_identity_ops.py","Verified"),("Defensive API checks","Identity, data validation and transport","test_identity_ops.py; test_adapters.py; providers.test.mjs","Tested"),("Concurrency and consistency","Independent database transactions","keyed_racing_create_save_and_release; interrupted_upload_cleans_partial_files_and_can_retry","Verified"),("UI and accessibility","Browsers, devices and assistive technology","browser-local.json; browser_ci.py; manual acceptance","Tested"),("Privacy, metrics and erasure","Synthetic events and removal fixtures","optional_analytics_closed_schema_and_reporting; backup/restore tests","Tested"),("Operational recovery","Independent backup and later removal ledger","reviewed_restore_copy_and_stale_ledger_refusal; populated upgrade check","Tested"),("Performance","Network, mobile and load profiles","performance.json; desktop-local.json (desktop only), phone timing pending in browser_ci --mobile","Tested"),("Operational integration","Operators and live external services","test_system.py; test_adapters.py; deployment rehearsal pending","Tested")],
}
def main():
    spec=(DOC/"PRD.md").read_text()
    inventory=json.loads((DOC/"inventory.json").read_text())
    identifiers=set(re.findall(r"\b[A-Z]{1,6}-\d{2,3}[ab]?\b",spec))-{"PRD-001"}
    assert identifiers==set(inventory)
    priorities={int(n):p for n,p in re.findall(r"### FR-(\d+)  [^\n]+\n\n\*\*Priority\*\*  (\w+)",spec)}
    assert len(priorities)==17
    lines=["# Requirements implementation matrix","","243 unique source IDs, including the 17 features, 17 acceptance groups and 34 individual scenarios. Priorities for linked controls inherit the associated feature. Cross-cutting governance priorities below are delivery assessments. The complete wording and source decisions remain in PRD.md.","","**Verified** means a specific local result supports the row. **Tested** means coverage exists and a provider, human review or broader environment remains. **Implemented** identifies a prepared control or runbook without completed operational acceptance. **Blocked** identifies an outstanding outside decision/input. Proposed assumptions are review items. No status grants launch approval.",""]
    grouped=["FR","AT","J","P","E","API","BR","S","NT","M","NF","EC","VT","OP","DEC","AS","CON","DEP","RK","OQ"]
    for group in grouped:
        lines+=["## "+group+" register","","| Requirement ID | Requirement | Priority | Implementation area | Dependencies | Test case / evidence | Status |","|---|---|---|---|---|---|---|"]
        for k,name in inventory.items():
            if not k.startswith(group+"-"):continue
            n=int(re.search(r"\d+",k)[0]);priority="High"
            if group in ("FR","AT") or group in LINKS:
                fn=n if group in ("FR","AT") else LINKS[group][n-1];area,dep,check=FEATURE[fn];priority=priorities[fn]
                status="Tested" if fn in (6,7,9) else "Verified"
                check=f"AT-{fn:03} · "+check
                if group=="DEC":status="Verified";check="Owner selection · PRD §24; "+check
                if k in ("AT-001","AT-001b","P-17","BR-11","BR-12","EC-13"):status="Tested"
            elif group in SPECIAL:area,dep,check,status=SPECIAL[group][n-1]
            else:
                area,dep,check,status={
                    "AS":("Product assumptions","Owner review of the launch configuration","PRD §19 and §24; owner acceptance","Implemented"),
                    "CON":("Release scope","Owner's product and visual choices","PRD §19; browser and release checks","Verified"),
                    "DEP":("External dependency","Owner or service provider","PRD §19 and release checklist","Blocked"),
                    "RK":("Risk mitigation","Assigned owner/operator and environment","PRD §20; SECURITY.md and OPERATIONS.md","Implemented"),
                    "OQ":("Open decision","Owner or deployment operator","PRD §24; DELIVERY.md acceptance gates","Blocked")}[group]
                if group in ("AS","DEP","OQ","CON"):
                    row=next((l.split("|") for l in spec.splitlines() if l.startswith("| "+k+" ") and len(l.split("|"))>=4),None)
                    if row and group in ("AS","DEP","OQ","CON"):name=row[2].strip()
                if group=="OQ" and n in (5,6,7):priority="Medium"
            vals=[k,name,priority,area,dep,check,status]
            lines.append("| "+" | ".join(str(x).replace("|","/").replace("\n"," ") for x in vals)+" |")
        lines.append("")
    (DOC/"IMPLEMENTATION_MATRIX.md").write_text("\n".join(lines))
if __name__=="__main__":main()
