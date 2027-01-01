# Venera novel source configuration

Independent repository starter for the new novel module. This is a versioned
catalog descriptor, not a Venera comic-source JS index. The current novel module accepts these descriptors via explicit local JSON
import (see https://github.com/Road-White/venera/pull/4). The merged online extension (see https://github.com/Road-White/venera/pull/7)
adds HTTPS URL import and `chapter-json`; use a build containing that merge.
Local import remains offline. URL import fetches only the descriptor JSON;
it does not contact its catalogs.
A reviewed active OPDS 2 descriptor can offer a one-time metadata preview
only after explicit user confirmation of lawful access to that source.
Preview does not follow links, fetch images, automatically acquire books or
execute plugins. An eligible same-origin, explicit open-access OPDS 2
`text/plain` link can be imported into the local library with separate user
confirmation of lawful access (UTF-8 TXT only, <=5 MiB, no credentials, redirects,
paywalls or DRM bypass). The `chapter-json` format supports a version-1 JSON `books` list
(`id`, `title`, `author`, `chaptersUrl`) and per-book version-1 JSON `chapters`
list (`id`, `title`, `textUrl`). Text links resolve relative to their containing
metadata URL, must be same-origin HTTPS and must be lawful UTF-8 content.
The app fetches only the selected catalog, chapter list or chapter after
confirmation, never the complete book automatically. The first-party original Venera example is enabled and pinned to the exact
public source tested by the Android release APK end-to-end test:
https://github.com/Road-White/venera/actions/runs/52602426886/artifacts/18180482770.
It contains only two original chapters, not a full online bookstore. Its terms
are in the pinned upstream example README. The independent
[US public-domain classics catalog](classics/README.md) links three fixed
GITenberg editions. Review local rights before use. Each book has a single
whole-text entry with the original license. Venera asks separately before
loading the list, the selected table of contents and the full text.
Import https://raw.githubusercontent.com/Road-White/venera-novel-configs/main/index.json
after merge. Preserve the catalog commit when merging. Changes to any
edition require fresh manual review, a new metadata commit and descriptor
pin, updated review evidence and a version bump. CI validates metadata only.
OPDS 1 remains unsupported; active status alone never authorizes network access.
Do not promote a source to active until its terms, rights and address have been
actually reviewed. The Project Gutenberg entry remains disabled.

Project Gutenberg documents an OPDS 1 feed at the address recorded in index.json
and plans to discontinue XML OPDS in 2027. Its entry is disabled pending client
support, lawful access per territory and compliance with its terms, including
contact information and restrained requests. Do not send automated link probes
or scrape/download books; use approved catalog methods only. See
https://www.gutenberg.org/ebooks/offline_catalogs and
https://www.gutenberg.org/policy/terms_of_use.

Run python3 -m unittest discover -s tests and python3 validate.py.
Validation checks version, unique keys, HTTPS DNS links without credentials, query strings, fragments or nonstandard
ports; exact descriptor fields, 256 KiB/200-source limits and review
dates and rejects active sources with stale manual review. Weekly CI uses no
network requests to catalogs. Update lastReviewed only after actual manual
rights/address review. No book content or credentials belong here.
