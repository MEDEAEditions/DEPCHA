---
title: Data contract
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
related: [workflows, ontology]
---

# Data contract

A TEI file under `Collections/<Collection>/TEI/` becomes a web page and an RDF graph without manual work in between. This document names what the file has to contain for that. The authoritative and complete description is `knowledge/data.md` in the repository of the presentation layer, [gams-www](https://zimlab.uni-graz.at/gams/projects/depcha/gams-www), and the machine-readable form is `Schema/depcha.odd` in this repository, whose rules each say which behaviour of the transformation they protect.

## In the header

- One identifier of the object, `publicationStmt/idno[@type='PID']`, for example `o:depcha.burgos.1`, and one collection, `publicationStmt/ref[@type='context']/@target`, for example `context:depcha.burgos`.
- `listPrefixDef` with the prefixes `bk` and `depcha`.
- `availability/licence/@target`, where the licence differs from CC BY 4.0.
- `unitDecl/unitDef` for every unit and currency, with exactly one `depcha:mainCurrency` that has a label and, for other currencies, `conversion` elements. The yearly sums are calculated in the main currency, and the transformation stops without it.
- Exactly one account holder with an `@xml:id`, marked `depcha:accountHolder`.

## Lists

Persons, organisations, places and taxonomies carry `ana="depcha:index"`, accounts are a `taxonomy` with `ana="bk:account"`. Every `@ref` in the text points to an entry of such a list with the same upper and lower case. Under model 1.2 place lists and taxonomies are read only in the `teiHeader`.

## In the text

- `bk:entry` marks the element that holds one transaction.
- `bk:money`, `bk:commodity`, `bk:service`, `bk:right` and `bk:tax` mark what is transferred, on a `measure` with `@quantity` as a decimal number and `@unitRef` or `@unit`.
- `bk:from` and `bk:to` mark giver and receiver, `bk:when` the date with `@when` or `@from` and `@to`, `bk:where` the place, `bk:status` a note on the state of the entry.
- `bk:total` and `bk:subtotal` mark sums that the source itself states.

The tutorial explains each token with an example. A token outside the closed list of the profile is an error. A new token enters the profile together with its mapping.

## Known deviations

Some collections do not meet the contract yet, for example because they have no transaction markup or because their main currency is an editorial decision. They are listed in `knowledge/data.md` of the presentation layer.
