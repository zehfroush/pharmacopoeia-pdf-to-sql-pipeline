# Sample output

Three of the 97 General Tests, as the pipeline stores them. The full data is in [jp18_sample.json](jp18_sample.json), whose fields match the `jp_documents` and `jp_document_sections` columns, with a section code in place of the internal parent ID.

| Test | Title | Printed pages | Sections |
|---|---|---|---:|
| 1.03 | Chloride Limit Test | 27 | 2 |
| 2.42 | Congealing Point Determination | 56–57 | 4 |
| 2.43 | Loss on Ignition Test | 57 | 2 |

## Before and after

| Section | Raw extraction | Repaired |
|---|---|---|
| 1.03, introduction | in terms of percentage `(z)` | in terms of percentage `(%)` |
| 2.42, section 2 | not higher than `209C` | not higher than `20°C` |
| 2.42, section 2 | within a range of `0.29C` | within a range of `0.2°C` |
| 2.43, introduction | `52.0z (1 g, 450 – 5509C` | `52.0% (1 g, 450 – 550°C` |

Without the repair, 20°C reads as "209C" and 0.2°C as "0.29C".

## One test as a section tree

```text
2.42 Congealing Point Determination          pages 56-57
├── INTRO  Introduction   description        page  56
├── 1      Apparatus      other              page  56
├── 2      Procedure      procedure          pages 56-57
└── 3      Note           other              page  57
```

The text of these three tests was compared with the printed pages. Figures are not extracted: test 2.42 refers to Fig. 2.42-1, and only its caption number is in the text.

## Source and terms

Source: Ministry of Health, Labour and Welfare, Japan, [The Japanese Pharmacopoeia, 18th edition (English), General Tests](https://www.mhlw.go.jp/content/11120000/000945683.pdf), used under the ministry's [terms of use](https://www.mhlw.go.jp/english/terms_of_use.html) and the [Public Data License 1.0](https://www.digital.go.jp/en/resources/open_data/public_data_license_v1.0).

The text was extracted and edited by Pouya Zehfroush using this pipeline. It is not an official version, the ministry has not reviewed it, and it must not be used as a laboratory procedure. The MIT licence of this repository does not cover it.
