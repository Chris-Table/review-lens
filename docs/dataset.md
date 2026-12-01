# Dataset: Sentiment Labelled Sentences (UCI 331)

Research date: 2026-11-30.

## Facts from the UCI page
| Item | Value |
| --- | --- |
| Creator | Dimitrios Kotzias |
| Donated | 29 May 2015 (page shows 5/29/2015) |
| Instances | 3,000 sentences |
| Sources | IMDb, Amazon, Yelp |
| Balance | 500 positive and 500 negative per site |
| Licence | Creative Commons Attribution 4.0 (CC BY 4.0) |
| DOI | 10.24432/C57604 |
| Paper | Kotzias, Denil, de Freitas, Smyth, "From Group to Individual Labels Using Deep Features", KDD 2015 |

## Facts from the bundled readme.txt
- Format: `sentence \t score \n`, score 1 = positive, 0 = negative.
- Sentences were selected randomly from larger review datasets.
- The authors tried to pick clearly positive or negative sentences; the goal was **no neutral sentences**.
- The authors ask users to cite the paper.

## Measured on the files in `data/reviews/`
| File | Rows | Pos / neg | Mean words | Max words | Extra duplicate copies | Rows with non-ASCII |
| --- | --- | --- | --- | --- | --- | --- |
| amazon_cells_labelled.txt | 1000 | 500 / 500 | 10.25 | 30 | 13 | 0 |
| imdb_labelled.txt | 1000 | 500 / 500 | 14.36 | 71 | 3 | 13 |
| yelp_labelled.txt | 1000 | 500 / 500 | 10.89 | 32 | 4 | 4 |

- Words are whitespace-separated. Duplicates are counted within a file, ignoring case and outer spaces.
- Each file is byte-identical to the copy in the extracted download (`data/raw/uci/`).
- Two IMDb sentences contain unusual line-separator characters. Split on `"\n"` only, as `build.py` does;
  `str.splitlines()` would break those rows.

## How we may use it (CC BY 4.0)
- Sharing and adapting are allowed for any purpose, including commercial.
- We must give appropriate credit, link the licence, and say if changes were made.
- We may not imply endorsement or add restrictions.
- Suggested footer: "Data: Sentiment Labelled Sentences, D. Kotzias, UCI Machine Learning Repository
  (doi:10.24432/C57604), CC BY 4.0. Sentences analysed unchanged; scores and statistics are ours."
- Link the licence: https://creativecommons.org/licenses/by/4.0/

## Limits (state these in the app or report)
1. **No neutral class.** Any neutral prediction from VADER counts as wrong (contract rule). Say so.
2. **Easy cases only.** Sentences were chosen to be clearly polar, so accuracy will likely be higher than
   on raw reviews (inferred, not measured).
3. **Balanced 50/50.** Real review streams are usually not balanced; precision would change (inferred).
4. **Small.** 1,000 sentences per site; per-source differences may be noise. Aspect and entity counts
   will be low.
5. **Sentences, not reviews.** No surrounding context, star rating, date, product or business ID.
6. **Old.** Published 2015; language and products are dated.
7. **Narrow domains.** Amazon file is cell phones and accessories (from the file name); results do not
   generalise to other products.
8. **Label source.** The readme does not describe annotator count or agreement, so label quality is unknown.
9. **Duplicates** slightly inflate frequency counts.
10. **Third-party text.** Sentences originate from review sites; we rely on the UCI CC BY 4.0 statement and
    did not check the original sites' terms.

## Citation
Kotzias, D. (2015). Sentiment Labelled Sentences [Dataset]. UCI Machine Learning Repository.
https://doi.org/10.24432/C57604 (assembled from the UCI page fields; check its "Cite" button for exact form)

## Sources
- https://archive.ics.uci.edu/dataset/331/sentiment+labelled+sentences
- https://creativecommons.org/licenses/by/4.0/
- Local: `data/raw/uci/sentiment labelled sentences/readme.txt`, `data/reviews/SOURCE.md`
