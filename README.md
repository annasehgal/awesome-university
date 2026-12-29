# Awesome University

Explore university courses, professional training, research tutorials and community curricula. Each entry describes what you can study and links to the educator’s materials.

| Start here | What you’ll find |
| --- | --- |
| [Browse by subject](docs/CATALOG.md) | Descriptions, access conditions and dated source records |
| [Courses and textbooks](docs/COURSES_AND_BOOKS.md) | MIT, Yale, Harvard, Stanford and OpenStax selections with a suggested first exercise |
| [International study materials](docs/OPEN_COURSES.md) | Short courses, lectures and practice books from seven universities |
| [Try a study route](docs/STUDY_ROUTES.md) | Suggested starting points and exercises in economics, history, calculus and AI |
| [Browse providers](docs/PROVIDERS.md) | Organizations grouped by provider type, including discovery leads |
| [Review the evidence](docs/VERIFICATION_REPORT.md) | Review depth, shared links and upcoming review dates |
| [Check link health](docs/LINK_REPORT.md) | Last scan and links needing review. New additions may still be pending. |

**Choosing a course?** Check its access note first. A public syllabus can lead to exercises that require enrollment, paid tools or a textbook. The two discovery guides link directly to provider pages and await human review. In the catalog, open “Details and sources” for prerequisites and evidence.

[Suggest a resource or correction](CONTRIBUTING.md) · [Verification policy](docs/VERIFICATION.md) · [Implementation and research](docs/IMPLEMENTATION.md) · [Citation](CITATION.cff)

## Rights

The [CC0 dedication](LICENSE) covers original descriptions and curated metadata to the extent contributors own the rights. The [MIT license](LICENSE-CODE) covers original software. Each linked work retains its own rights and attribution requirements. Provider names identify sources. Inclusion implies no partnership or endorsement.

## Preview the directory

Run `.venv/bin/python scripts/build_site.py` and open `_site/index.html` locally. The page combines catalog records with both discovery guides. Edit those sources and rebuild to refresh the directory.

To publish, select GitHub Actions under Settings → Pages and set the repository variable `PUBLISH_DIRECTORY` to `true`. Run the Directory site workflow on main. Future pushes to main rebuild and publish the site automatically.
