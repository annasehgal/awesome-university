# Implementation report

The initial checkout contained README.md, LICENSE and LICENSE-CODE on main at 1028e75, tracking origin/main. The directory uses the existing CC0 dedication and MIT software license.

## Architecture

JSON Schema draft 2020-12 defines resources, providers, platforms and subjects. Each provider owns its own resource directory. The edition ID addresses a single record while the series ID groups related offerings. Provider IDs identify the publisher and platform IDs describe its teaching channels. Subject tags can span disciplines. The first tag determines placement in the generated catalog. Records work independently of the Markdown renderer and can support a future search index.

The registry includes organizations still awaiting course review. Country codes identify academic locations where recorded. The industry and research registries include named programs and labs to preserve their discovery routes. The Missing Semester is indexed as an educator-led project and Full Stack Open under Helsinki. Maintainers can expand any category without a quota.

## Existing projects and discovery

| Source | Approach and lessons for this directory |
| --- | --- |
| [awesome-courses](https://github.com/prakhar1989/awesome-courses) | Subject-organized CS recommendations bring readers directly to materials. Its contribution section offers a starting point for community submissions. Here each edition carries structured evidence. |
| [OpenUnivCourses](https://github.com/kabartay/OpenUnivCourses) | Searchable ML offerings, year-specific links and weekly checks address edition drift. Our link report adds a manual queue for access and content review. |
| [Awesome CS Courses](https://gist.github.com/hightemp/40a4851736a8d05a789199eea39cbeaf) | This publicly shared list highlights freely available assignments and exams. Its relationship to similarly named lists and current review cadence are unclear. |
| [Full-stack ML courses](https://github.com/Adrian-Dupuis/awesome-full-stack-machine-courses) | A focused engineering list invites pull requests. Its narrow focus helps discovery within a specialty. |
| [OSSU](https://github.com/ossu/computer-science) | A sequenced curriculum gives prerequisite context. Community discussions consider replacements. Our records can supply evidence for future learning paths. |
| [Awesome](https://github.com/sindresorhus/awesome) | Curation guidance emphasizes researching candidates. The rubric makes the resulting evidence visible to readers. |

Community discovery included a [Missing Semester discussion](https://news.ycombinator.com/item?id=47124171) and a [recommendation of Yale history lectures](https://www.reddit.com/r/CIVILWAR/comments/1rdxilx). Their official course sites supplied the catalog evidence. A public X search produced no lead used in the pilot.

## Operations and coverage

Pull requests run offline schema, duplicate, source and generated-file checks. The weekly workflow runs Mondays at 07:23 UTC on the default branch and supports manual dispatch. A read-only job checks the catalog and uploads the link report. A separate publisher proposes only that report on a reusable review branch. GitHub Actions and permission for Actions to create pull requests are deployment prerequisites. The local pilot exercised the checker and generator. Manual dispatch delivered [the first report PR](https://github.com/annasehgal/awesome-university/pull/1). A [hosted branch dispatch](https://github.com/annasehgal/awesome-university/actions/runs/51771486057) tested both jobs and produced [a report-only PR](https://github.com/annasehgal/awesome-university/pull/8). The test used a temporary branch target. Scheduled execution on the default branch is a separate check. See [GitHub’s repository settings](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/enabling-features-for-your-repository/managing-github-actions-settings-for-a-repository).

Use the [evidence inventory](VERIFICATION_REPORT.md) for current counts and the [link report](LINK_REPORT.md) for observed barriers. Most pilot resources have basic source verification. Catalog coverage is strongest at Stanford and in computing. International, humanities, research and industry leads in the registry provide a queue for deeper reviews. Prioritize directly accessible lessons and exercises, then document access to grading and credentials. Several Stanford sites use rolling URLs. Preserve dated archive links as providers publish them.

See the [repository benchmark](REPOSITORY_BENCHMARK.md) for the dated baseline and follow-up work.
