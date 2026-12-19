# Ashmith Creations delivery

**React and Django edition · 19 December 2026**

This source release implements the MVP in AC-PRD-001. The subsequent owner request selects React for the interface, Django for the server and red-to-black gradients with a horror-thriller mood. Those selections supersede the original gold and multicolour palette in the visual reference. The PRD and the original reference remain available for tracing the layout and interactions.

## Visitor experience

The circular AC mark is centred above the two-tone, distressed wordmark. Four cinematic poster cards use a red eclipse, a camera, a neon portrait and a glass-fragment portrait. The layout uses one row on desktop, two columns at intermediate widths and stacked, horizontally cropped cards on phones. Public pages keep native links, visible keyboard focus and a reduced-motion mode. Phone navigation exposes the same published anchors.

- Stark has a reserved permanent address, film synopsis, trailers, a poster and ordered character photographs.
- The two social galleries use independently published thumbnails. Each Instagram item can lead to either supported platform.
- An Edit is a shareable project with one description, ordered images and embedded video references. The same workflow covers personal and commissioned work.
- The WhatsApp action prepares a general or project-specific draft. Visitors send it in WhatsApp. Missing contact details have an explicit unavailable state.
- A link to the original remains accessible alongside each video. Playback requires a visitor action.

## Publishing and ownership

One owner signs in by email and password. The private panel supports creating and editing drafts, uploads, reordering, private preview, publication, withdrawal and restoration. Version checks protect concurrent edits. An authenticated preview is bound to its record and saved revision. The public projection reads the released revision. Removing its final live reference closes fresh public access to a controlled image.

The admin can replace category artwork, the logo, About text and the WhatsApp destination. The About navigation link appears after the biography is published. The general WhatsApp action is available once the corresponding settings are live. The initial installation includes illustrative images and unfilled private records. Provide the real work and business details through the admin panel.

## Release boundaries

| Scope | Delivery |
| --- | --- |
| FR-001 through FR-016 | Included in the base site. The local installer uses SQLite, on-disk media and a local mailbox. |
| FR-017 | Included as a separate patch at `releases/phase-2.patch`. The base release keeps Stark as the single film. |
| Hosting | The provided Dockerfile and Railway instructions target the same source and compiled interface. The hosting account, public domain, private database, persistent storage and SMTP delivery require deployment configuration. |
| Launch acceptance | Verify the owner mailbox, privacy notice, approved media, embedding settings, WhatsApp destination, recovery plan and final devices on the deployed domain. |

See [README](../README.md), [Railway guide](RAILWAY_DEPLOYMENT.md) and [test report](TEST_REPORT.md).
