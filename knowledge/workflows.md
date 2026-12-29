---
title: Workflows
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
related: [data-contract, ontology]
---

# Workflows

This document describes how a source becomes published data and which checks lie on the way. The checks and the transformation are part of the presentation layer, [gams-www](https://zimlab.uni-graz.at/gams/projects/depcha/gams-www), whose `knowledge/testing.md` describes them in full.

## From TEI

1. Copy `Collections/Template/template.xml` into `Collections/<Collection>/TEI/` and add `context_dc.xml` beside the folder.
2. Encode the source after the [data contract](data-contract.md) and the tutorial.
3. Run the checks below and correct the TEI until no error remains.
4. The maintainers ingest the TEI into GAMS with Cirilo, which runs `depcha-TORDF.xsl` and stores the RDF beside the TEI.

The scripts under `Preprocessing/` help with step 2. They build a list of places from the `placeName` elements (`listPlace_from_placeName-IDs`), a taxonomy of accounts or commodities from the markup (`accountTaxonomy_from_markup`, `commodityTaxonomy_from_markup`), fetch tables from FromThePage (`getDataFromFromThePage`) and convert the older `#bk_entry` annotation to `bk:entry` (`srbas_to_depcha`). The folder `transkribus_pageXML_to_depcha_dataset` is an experiment of 2022 that reads PAGE XML from Transkribus.

## From a table

Where a ledger exists only as a table, `Preprocessing/csvToRDF_python/csvToRDF.py` turns the CSV and a JSON configuration into RDF of model 1.2, which is ingested without TEI. Its `ReadMe.md` describes the configuration. The current results are in `Collections/Washington/rdf/`. `WORKFLOWS/csvToXML/` holds earlier trials of turning tables into TEI.

## Checks

With both repositories cloned, run in `local-test-build/` of the presentation layer:

```
uv run check_tei.py <file.xml>
node build-rdf.mjs --label current <file.xml>
uv run check_rdf.py --label current --shapes shapes/bookkeeping-1.2.ttl
```

The first command applies the TEI profile, the second runs the transformation used at ingest, and the third looks for references that lead nowhere and for deviations from the model. The variable `DEPCHA_DATA_ROOT` names the folder of this repository where it is not found by itself. A file with an error of the TEI check is not ingested.

A change to a published file is compared before and after. Build the RDF under two labels and run `check_rdf.py` with `--baseline`, so that every difference in the graph is one that was intended.
