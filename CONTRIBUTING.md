# Contributing

For a specific resource awaiting human review, use the [curation guide](.github/skills/catalog-curation/SKILL.md). Discovery rows participate in link checks. Move an entry into the catalog once a person has checked the primary source against the rubric.

Suggest a resource through the resource issue template, or send a focused pull request. For a correction, include the record ID, field, primary source and date checked. Follow the [community code](CODE_OF_CONDUCT.md).

1. Search the registry and course titles, including alternate codes. Use the existing provider and series IDs when adding an edition.
2. Follow discovery leads to a provider, instructor or officially linked repository. Inspect what a learner can actually open. Follow the [review rubric](docs/VERIFICATION.md).
3. Copy a similar JSON record under the appropriate provider in data/resources. Use a unique, stable filename matching its ID. Keep earlier editions. Use null for unconfirmed details and record relevant limitations.
4. Choose tags from data/subjects.json. Put the main subject first. Add a tag only when an existing one cannot describe the topic. Identify hosted platforms by their owner in data/platforms.json.
5. Write your own description. Link to the originals, record applicable license terms and respect third-party exceptions. Submit only material you can contribute under the repository licenses.
6. With Python 3.12, run the following from the repository root.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python scripts/catalog.py --write
.venv/bin/python scripts/catalog.py
.venv/bin/python -m unittest discover -s tests
```

The tests cover resource identity and metadata, provider/platform and subject
references, generated indexes, and link-check network and rate-limit handling.

Include regenerated indexes in the same change. Describe which pages you inspected, what required an account, and which claims still need review. A maintainer can run the optional network check with `.venv/bin/python scripts/links.py`.

## Working in parallel

Name the provider or change in your branch, for example `catalog/openlearn-access`. Agree on who edits each record before starting. Research can run in parallel. Refresh each PR against main in sequence, reconcile source records first and regenerate indexes from the combined data. Preserve independent tests from both branches. Rerun validation and review the final diff after every update.

For a correction such as OpenLearn, distinguish hours of study from the requirements for a participation statement. Record what opened anonymously, link the exact page and leave academic credit unknown unless the provider confirms it. For a schema change, include one example that must pass and one that must fail.

Use `python3 scripts/links.py --coverage` for an offline comparison with the last scan. For network checks follow [the isolation policy](SECURITY.md). See [agent guidance](AGENTS.md) for delegation and handoffs.
