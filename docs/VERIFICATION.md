# How to read and review a record

Assign the highest cumulative level supported by the sources. Record the local calendar date of the human review. Keep official evidence with the edition. Social recommendations belong in discovery notes.

| Level | Evidence required |
| --- | --- |
| 1 · Identity | Match the title, provider, code where applicable, topics and description to a primary page. Disclose reliance on indexed provider text. |
| 2 · Structure | Inspect the schedule or syllabus. Check preparation, instructor and edition against it and explain gaps. |
| 3 · Materials | Inspect representative instructional content and exercises. Document the types and scope sampled, including missing solutions and inaccessible files. |
| 4 · Access | Test learner-facing materials without credentials first. Document actual barriers for readings, videos, submissions, grading, certificates and credit where applicable. Respect login gates. |
| 5 · Learning experience | Trace the progression from prerequisites through instruction, practice and assessment. Document evidence that learners can achieve the stated objectives with the accessible material. |

A null field means unconfirmed. A materials URL can lead to an index, an individual sample or an enrollment gate. Free-preview describes the accessible portion. An archived edition can remain valuable indefinitely. Record explicit provider conditions for any credit or certificate. Review older evidence after 180 days.

The weekly report records a bounded anonymous HTTP request per URL, checks redirect and error responses, and flags some login pages and JavaScript challenges. It samples the first 32 KiB of HTML. Reviewers inspect redirect destinations, platform changes, media playback, file permissions and edition drift. A successful response alone cannot verify those properties.

## Recording evidence

At level 2, cite a syllabus or lecture index among the sources or describe the structure in `verification.observations.structure`. A person must still inspect the schedule. A public file alone cannot establish that the whole course is accessible.

For higher levels include cumulative, nonempty notes under `verification.observations`. At level 3, `materials` describes the lesson and practice sampled. At level 4, `access` describes what opened anonymously and what required login, payment or special equipment. At level 5, `progression` traces an objective through practice and assessment. Link the supporting pages in `verification.sources`. A validator can check the presence of notes. The reviewer must assess their accuracy.

Use `video_warning` for a retained video link known to be unavailable or unreliable. Keep its history in the review notes. Use `companion` for standalone course notes. Keep the human review date unchanged when doing automated maintenance.

The review calendar starts flagging entries on day 181. Run `python3 scripts/links.py --coverage` offline to see URLs missing from the saved snapshot. The next weekly scan refreshes the response classifications and overdue list.
