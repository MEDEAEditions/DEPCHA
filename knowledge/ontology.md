---
title: Ontology
project:
  name: DEPCHA (Digital Edition Publishing Cooperative for Historical Accounts)
  repository: https://github.com/MEDEAEditions/DEPCHA
method:
  name: Promptotyping
  url: https://lisa.gerda-henkel-stiftung.de/digitale_geschichte_pollin
status: draft
language: en
created: 2026-12-30
updated: 2026-12-30
authors: [Christopher Pollin]
generated-with: Claude Code (Claude Opus 5.6)
related: [data-contract, workflows]
---

# Ontology

DEPCHA describes the content of an account book as transactions that consist of transfers. A transfer moves money, goods, services or rights from one economic agent to another. The Bookkeeping Ontology defines these terms and aligns them with CIDOC CRM.

## Files

| Path under `Ontology/` | Content |
|---|---|
| `bookkeeping-ontolgy/version_1.2/depcha-ontology.xml` | Bookkeeping Ontology 1.2, in force and frozen |
| `bookkeeping-ontolgy/version_1.3/` | draft of version 1.3 with class tree, modelling examples and the OWL draft `bookkeeping-1.3.draft.ttl` |
| `bookkeeping-ontolgy/version_1.1/` | former version, kept for reference |
| `depcha-ontology/depcha-ontology.xml` | dataset statistics and yearly sums of the website |
| `historicalunits-ontology/historicalunits-ontology.xml` | historical units, currencies and conversions |

The spelling of the folder `bookkeeping-ontolgy` is kept, because the documentation refers to it.

## Versions

All versions share the term namespace `https://gams.uni-graz.at/o:depcha.bookkeeping#`. A dataset states the version it follows in its header, with `dcterms:conformsTo` and the version IRI `https://gams.uni-graz.at/o:depcha.bookkeeping-1.2` or `-1.3`.

All published data follow 1.2. Version 1.3 is a draft that no published data use. It gives dates and accounts nodes of their own, types every number and date, and marks statements that were derived by a rule. The transformation, the differences between the versions and the principles behind 1.3 are described in `knowledge/tei-rdf-mapping.md` of the presentation layer, [gams-www](https://zimlab.uni-graz.at/gams/projects/depcha/gams-www).

The rationale of the model is set out in Pollin, C. (2025). *Modelling, Operationalising and Exploring Historical Information. Using Historical Financial Sources as an Example*. Dissertation, University of Graz. https://resolver.obvsg.at/urn:nbn:at:at-ubg:1-220602
