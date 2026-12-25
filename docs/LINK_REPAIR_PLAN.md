# Link repair plan

Prepared 2026-12-25 from `LINK_REPORT.md` and the manual findings in `LINK_REVIEW_NOTES.md`. This plan is documentation for future record updates; it does not change catalog records or generated indexes.

## Repair priority

### P0 — Remove or replace confirmed unavailable media

| Record | Finding | Repair | Historical treatment |
| --- | --- | --- | --- |
| [Stanford CS329Z Fall 2026](https://cs329z.stanford.edu/) | The current YouTube link [DGI4vucR71w](https://youtu.be/DGI4vucR71w) was reported unavailable. The course page and lecture slide link remain distinct, reachable primary resources. | Replace the broken `video` material only after matching a still-published recording to the named course edition. Until then, keep the course homepage and lecture slides, and record the video as unavailable. Do not silently substitute an unrelated term or third-party recording. | Preserve the Fall 2026 edition and every remaining official course link. |
| [Stanford CS234 Winter 2018](https://web.stanford.edu/class/archive/cs/cs234/cs234.1184/) | The historical mvideox recording URL returns DNS failure in both automated and manual review. | Preserve the Winter 2018 archive and schedule; use those official pages as the primary record. Find an official CS234 recording or playlist with matching Winter 2018 content before replacing the historical video URL. A newer playlist may be useful as supplemental material, but is not an edition replacement. | Keep the mvideox URL in the repair history; do not replace it with a later course edition merely because the course code is the same. |

### P1 — Retry network and certificate failures; do not mark dead

| Record | Finding | Repair |
| --- | --- | --- |
| [CMU 15-445/645 Fall 2024](https://15445.courses.cs.cmu.edu/fall2024/schedule.html) | Connect timeout for the schedule; manual review also reported timeout. | Retry from a stable network. If recovered, retain the official Fall 2024 schedule and provider lead. If consistently unavailable, check CMU's current 15-445/645 course archive before any replacement and preserve this edition. |
| [AMD AI Academy](https://www.amd.com/en/developer/resources/technical-articles/2025/join-amd-ai-academy-.html) | Automated read timeout, while a reader opened the article and confirmed its training description. | Keep the lead as available evidence. Recheck individual AMD Academy courses, enrollment and certificate terms separately instead of declaring the URL broken. |
| [IIT Kharagpur / NPTEL 106105152](https://www.nptel.ac.in/courses/106105152) | SSL failure in the automated check; manual review confirmed the course page and July–September 2026 offering. | Keep the official NPTEL URL. Recheck the SSL/DNS result and update access or enrollment text only after a second public confirmation. Enrollment closure does not make the historical course URL dead. |

### P2 — Normalize redirects and review blocked sites, without removal

| Record or URL | Finding | Repair |
| --- | --- | --- |
| [Meta AI Learning Hub](https://ai.meta.com/learn/) | 301 redirect. Manual review reached the learning hub. | Keep the provider lead and update to the destination only if the destination is stable and remains on an official Meta domain. A separate FAIR course should not be invented from the hub. |
| [Stanford CS193T archived syllabus](https://web.stanford.edu/class/archive/cs/cs193t/cs193t.1272/course/syllabus) | 301 redirect and manual review reached the syllabus. | Follow the redirect once and, if stable, use the resolved official Stanford URL. Keep the Autumn 2026 edition and the course's lecture, assignment and video links. |
| [NYU Open Education](https://cds.nyu.edu/open-education/) | Automated 403; manual review confirmed the public overview and offerings. | Keep the hub. Avoid catalog-level claims until individual recordings, slides and starter code are checked; preserve access and credential details when they vary. |
| [Stanford Online Free Courses](https://online.stanford.edu/free-courses) | Automated 403; manual review reached the landing page. | Keep the platform lead and disclose that individual enrollment and credential terms were not verified. |
| [UT Austin training](https://tech.utexas.edu/services/training/) | Automated 403; manual review reached the training directory. | Keep the campus lead. Check LinkedIn Learning eligibility separately for students, faculty and staff. |
| Columbia, Johns Hopkins, OpenLearn, Otago, Snowflake, Unreal Engine and Argonne URLs with automated 403s | These are access or anti-automation responses, not evidence of missing resources. | Preserve manually confirmed public resources and discovery hubs. Recheck individual offerings independently; mark login or institutional eligibility only when observed. |

### P2 — Resolve edition mismatch before any CS336 assignment repair

| Record | Finding | Repair |
| --- | --- | --- |
| [Stanford CS336 Spring 2025 and Spring 2026](https://cs336.stanford.edu/) | Both editions link to the same assignment repository branch, [assignment1-basics](https://github.com/stanford-cs336/assignment1-basics/tree/main). The repository README identifies the materials as Spring 2025, not Spring 2026. | Treat this as an edition mismatch, not a broken link or a dead resource. Keep both historical editions and the shared branch while a Spring 2026-specific official assignment is found or the Spring 2026 site confirms that the 2025 branch is intentional. Check the assignment PDF and repository provenance before changing either record. Do not silently rewrite the Spring 2025 or Spring 2026 edition. |

### P2 — Document login and enrollment gates

| Resource | Current evidence | Repair |
| --- | --- | --- |
| [Stanford CS109 Problem Set 1](https://psetapp.stanford.edu/fall26/pset1/splash) | A single sign-on prompt was observed. | Keep the assignment link and describe sign-in before participation. Do not classify the assignment as unavailable. |
| [Cloudflare Explore Cloudflare DNS](https://learn.cloudflare.com/courses/explore-cloudflare-dns) | Public overview confirmed; enrollment/start requires login. | Keep the course and add login as a participation requirement. |
| [OpenLearn Starting with Psychology](https://www.open.edu/openlearn/health-sports-psychology/psychology/starting-psychology/content-section-0?intro=1) | Public course materials; account needed to start and record achievements. | Keep the resource and distinguish public materials from account-based achievement tracking. |
| AWS Skill Builder and catalog URLs | Signed-out catalog or course pages may be reachable; enrollment behavior remains untested. | Keep provider and course links. Mark only participation, progress saving or exam access as unknown until a logged-out and login-required test can be stated accurately. |

### P3 — Browser challenges and discovery leads

Keep Code in Place, UBC DIY Media, MongoDB University and JavaScript-challenged pages as valid leads unless a later reader verifies missing content or a stable official replacement. Where an individual course or toolkit is reviewed, replace or add that exact resource rather than changing the provider-level lead.

## Respect historical editions

- Do not redirect an older course record to a later offering.
- Keep the historical edition in the course title and identifier.
- A new homepage or archive may be used for shared course context, but the material URLs should match the named edition.
- When replacing a missing recording, confirm instructor, term and lecture sequence against the official archive.
- A 200 response or a redirect is not proof that the exact old syllabus, recording or assignment remains equivalent.

## Cross-check rules for future catalog work

1. Confirm that the replacement is on an official provider or institution domain.
2. Confirm title, course code, term and instructor against the record.
3. Confirm anonymous access to the exact artifact, then document login or enrollment barriers.
4. Preserve historical URLs or explain why an archive no longer exists.
5. Record temporary network failures as unknown, not dead.
6. Do not use third-party reposts as official replacements unless no official source remains and the historical status is explicitly disclosed.

## Verification limits

The manual findings already establish several browser observations that supersede automation classifications. External DNS resolution was unreliable during this audit, so the network-failure items remain unconfirmed and should be retried before any catalog action. No official replacement was confirmed for the CS234 Winter 2018 recording or the CS329Z unavailable video.
