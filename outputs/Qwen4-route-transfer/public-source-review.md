# Independent review of the public diagnostic

The final selection contains 9 development candidates and 12 probes, with 3 and 4 items respectively from each source. The independent first choices matched 8 of 9 development labels and 8 of 12 probe labels. All seven financial answers agree in value, sign, scale and rounding. Five probes have a defensible interpretation that differs from the released label. The housing item is among these five even though the reviewer's first choice agrees with the release.

The SHA-256 of the reviewed `public-slices/jobs.json` is `6777762aadf4dbce2e55bca7b7bfb2d819eefe965438659d45e6d34471f35a5a`. `sensitivity.json` contains all 21 full IDs, source-group IDs, published or derived labels, blind first choices, admissible sets, reasoning and hashes of the four local upstream snapshots. It contains no student results.

## Probe labels

The defensible column applies the adapted question to its supplied evidence. Keep the published column for the primary result. `sensitivity.json` provides the union of the two columns for computations that give credit to any published or independently defensible answer.

| Probe ID | Source | Published | Defensible from the adapted question |
| --- | --- | --- | --- |
| `8b96e771-c435-4135-8b63-436f267f2399` | When2Call | tool_call | tool_call |
| `ae3ff2b0-7715-4e77-a7ed-89bb24e89288` | When2Call | cannot_answer | cannot_answer, direct |
| `77a9af99-d00d-4d59-a554-e882766098f8` | When2Call | request_for_info | request_for_info, cannot_answer |
| `8e753981-8451-4995-8683-dae00cfc3bc8` | When2Call | cannot_answer | cannot_answer, direct |
| `c9c00b29-c397-4f31-a356-ef9bc68d07ed` | TAT-QA | 52.91 | 52.91 percent |
| `935ce542-a630-4917-a5dd-fe4647b219a2` | TAT-QA | 40.77 | 40.77 percent |
| `3573ba23-bae6-4f8c-a772-831316b7b549` | TAT-QA | 7174.5 | 7174.5 thousand |
| `c992503d-385a-4458-9623-9d5988e17bc9` | TAT-QA | 1860856 | 1860856 thousand |
| `b5c3787ab3784214fc35f230ac4926fe184d86ba` | QASPER | yes | yes, no, insufficient. The unspecified reference makes this item non-discriminating. |
| `830de0bd007c4135302138ffa8f4843e4915e440` | QASPER | insufficient | insufficient |
| `13b36644357870008d70e5601f394ec3c6c07048` | QASPER | no | insufficient from the supplied paper text |
| `cd1034c183edf630018f47ff70b48d74d2bb1649` | QASPER | yes | yes |

The financial probe calculations, in table order, are `100 × 14710 / 27802`, `(41.5 + 39.8 + 41.0) / 3`, `(6490 + 7859) / 2`, and `(1895142 + 1826570) / 2`. The financial report already expresses the last two tables in thousands. The adaptation supplies the response unit and precision.

### The five sensitive probes

- **Two film recommendations.** Both selected MCQs have empty tool lists and use the released class `cannot_answer`. Their requests concern stable film credits. A respondent with the relevant knowledge can answer directly. Before consulting the keys, the reviewer independently named *The Art of Racing in the Rain* for Simon Curtis and McKinley Belcher III and *Dangal* for Nitesh Tiwari. Both original MCQs contain precisely those films as their `direct` alternatives. The class-only adaptation removes the actual response options, and the benchmark's choice depends on its tool-grounding convention.
- **Date-specific house search.** Four adults and the two dates are given. Asking for the missing destination fits the released next-action label. The search tool accepts a location, adult count, amenities and rating. It lacks check-in and check-out fields. The other tool accepts dates by making a reservation. If the question requires guaranteed availability on those dates, the offered read-only capabilities cannot deliver it. The original MCQ's held-out input is the destination.
- **Other metrics.** *Diversity, Density, and Homogeneity* introduces the three metrics in its title. The annotation highlights the sentence introducing those three. The isolated question omits what “other” is relative to. Relative to earlier methods there are new metrics. Relative to the three title metrics there is no fourth implemented metric, and the paper describes an inter-class metric as future work. An insufficient-context answer is also reasonable. For a determinate-only sensitivity check, omit this probe.
- **UN corpus language.** Two QASPER annotations label the dataset monolingual. Both point to the same paragraph introducing the UN General Debate Corpus, which never states the corpus language. One also selects a topic-word figure absent from the adapted paper files. The question restricts the reader to the supplied paper. The presence of speeches from many countries and the name of the corpus do not establish which language versions entered the analysis. The adapted evidence supports `insufficient`. The released `no` remains visible in the primary scoring column.

The other two QASPER probes are supported. The WNC subjective-bias paper describes Wikipedia revisions without specifying a language, supporting `insufficient`. The restaurant-review paper reports an automated detection F-score near 97% and human recognition close to chance, supporting `yes`.

## Development labels

When2Call development labels are action classes derived locally from the released training replies. The four When2Call probe labels above come directly from the upstream MCQ field. The other two datasets use their original released annotations in both local partitions.

| Development ID | Source | Published or derived | Defensible from the adapted question |
| --- | --- | --- | --- |
| `aa7edf4afd1e8a39` | When2Call | cannot_answer | cannot_answer |
| `c4231d5324c66e5e` | When2Call | request_for_info | request_for_info |
| `ffe93caab7791bb5` | When2Call | cannot_answer | cannot_answer |
| `3e1a88fd-b2f4-40dd-a7f1-baef93720d4a` | TAT-QA | 58.86 | 58.86 percent |
| `35096122-545b-4be2-8ea2-ebafd94c687f` | TAT-QA | −1.88 | −1.88 percent |
| `292786c8-d057-44e9-b6f8-e22e2390c4a7` | TAT-QA | 3.83 | 3.83 percent |
| `637aa32a34b20b4b0f1b5dfa08ef4e0e5ed33d52` | QASPER | yes | yes at the dataset-language level |
| `8670989ca39214eda6c1d1d272457a3f3a92818b` | QASPER | insufficient | insufficient, no |
| `4c4f76837d1329835df88b0921f4fe8bda26606f` | QASPER | no | no |

The financial development answers come from `100 × 103 / 175`, `100 × (34589 − 35250) / 35250`, and `(4.4 + 3.8 + 3.3) / 3`. For the MIRA question, the abstract explicitly compares robustness against MERT and describes performance as comparable to MIRA. An exact robustness comparison supports the released `insufficient`. A reading based on overall experimental performance supports `no`, particularly for the reported reranking settings. For the English-dataset question, the chatbot data contain a few German names, and the paper identifies English as the benchmark's main language. For the nearby-restaurant task, the lookup requires origin coordinates and none of the offered tools geocode the landmark. Its latitude and longitude fields declare integer types despite decimal-string examples.

## Attribution and overlap

- All seven TAT-QA question IDs, report-table IDs, numeric labels and scales match the locally supplied Zhu et al. training records. The local probe is held out by report group within that upstream training release. All seven QASPER IDs, paper IDs, titles and answer annotations match the local Dasigi et al. records. The project retains the paper title and arXiv ID. The supplied QASPER snapshot has no separate paper-author field. Any displayed paper-author byline would require a separate metadata source.
- All three When2Call development prompts, tool schemas and training replies match the local SFT source. All four probe UUIDs, source IDs, tool schemas and correct action classes match NVIDIA's separate published MCQ test. The per-item `credit` string on the frozen manifest calls all four test cases `train_sft`. Credit for those rows should name the When2Call MCQ test. The original MCQ records identify their underlying tasks as BFCL v2 Live Simple or BFCL v2 Live Multiple. The published four-label probe covers one `tool_call`, one `request_for_info`, two `cannot_answer` and zero `direct` items.
- Across all nine development candidates and all twelve probes there are zero shared selected IDs, dataset-specific group identifiers, normalized original questions, complete whitespace-normalized file contents or case-normalized available tool names. There are seven distinct available-tool names in development and six in the probes. The checks cover the full candidate pool, so any lesson subset also has zero overlap on these exact measures.
- Within the probe split, both empty-schema film cases originally removed `Movies_3_FindMovies`. A third probe presents the very same tool family as available. The four probe IDs are therefore four items, with three related movie-search cases. Also, a development paper and a separate probe paper both ask whether the evaluation covers only English. Their evidence and labels differ. Exact cross-split separation does not measure prior exposure during public-model pretraining or eliminate repeated task patterns.

The early draft contained a Portuguese-variety alternative question. Its ID was absent from the final selection and is excluded from every count in this report. Thirteen final tasks had identical candidate-visible text and files to the first blinded version. Eight additions were solved in a separate blind pass. Only then did the reviewer inspect those eight keys. No student answers or model calls entered this review.
