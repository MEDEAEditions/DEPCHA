# DEPCHA data

Source data of DEPCHA, the Digital Edition Publishing Cooperative for Historical Accounts. DEPCHA collects account books, ledgers, city accounts and tax rolls from partner projects in Europe and North America and publishes them at https://gams.uni-graz.at/context:depcha. This repository holds the TEI of the collections, the tabulated ledgers with their conversion script, the TEI profile, the tutorial and the sources of the ontologies.

## Where to find things

| Path | Content |
|---|---|
| `Collections/<Collection>/TEI/` | the curated TEI, the only TEI that is checked, transformed and published |
| `Collections/<Collection>/context_dc.xml` | Dublin Core metadata of the collection, fields described in `Collections/ReadMe.md` |
| `Collections/Washington/rdf/`, `Collections/Marprof_Gervais/RDF/` | collections that exist as RDF only |
| `Collections/Template/template.xml` | starting point for a new collection |
| `Schema/depcha.odd` | TEI profile with the rules every published file has to meet |
| `Tutorial/TUTORIAL.xml` | annotation tutorial with examples |
| `Ontology/` | Bookkeeping Ontology, DEPCHA ontology and historical units |
| `Preprocessing/` | scripts that turn other sources into TEI or RDF, among them the CSV workflow in `csvToRDF_python/` |
| `digital-edition/` | work in progress on the Basel city accounts, with its own README |
| `TORDF/` | older copies of the stylesheets, not in use. The stylesheets in force are in the presentation layer |

Folders named `archive`, `raw` or `preprocessing` inside a collection keep earlier working states. They are not published, and their annotation may follow older conventions. Some files are stored several times, and the folders `InfoVis/SPARQL_Query` and `Literature/Papers` exist a second time in another case, so a clone on Windows or macOS shows one folder for both.

## Knowledge

- [Data contract](knowledge/data-contract.md) states what a TEI file needs before it can be published.
- [Workflows](knowledge/workflows.md) describes the ways from a source to published data and how to check them.
- [Ontology](knowledge/ontology.md) explains the model versions and which file is in force.

The stylesheets that turn the TEI into web pages and RDF, the local checks and the full documentation live in the repository of the presentation layer, [gams-www](https://zimlab.uni-graz.at/gams/projects/depcha/gams-www). Where both repositories describe the same thing, the presentation layer is authoritative.

## Working here

- Correct errors in the TEI, never in the RDF derived from it.
- Run the TEI check before committing a file under `Collections/<Collection>/TEI/`, see [Workflows](knowledge/workflows.md#checks).
- Avoid new paths that differ only in case from an existing one, because they collide on Windows and macOS.
- Leave lock files and thumbnails out of a commit. Earlier states of a file are in the Git history, so a copy is not needed.

## Licence

Each TEI file states its licence in `availability/licence/@target`. Where it states none, the published data are under CC BY 4.0. The repository has no licence file yet.
