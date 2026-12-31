# Two rival explanations

Declared after observing the two primary pilots. All cases are now exposed development material. This diagnostic reuses the seeds and data. It cannot serve as a replication of the first run.

## Were the intermediate labels necessary on every pass?

Fixed length four gave 100% training across all seeds but only 47.3% average seven-step accuracy. The step loss gave 99.5% on the longer test. A rival explanation is that the model had never been asked to produce a valid result at lengths one through three.

Keep the initial matrices, optimizer, step count and batches fixed. With one terminal target per row per update, cycle through prefixes of length one, two, three and four for 600 updates. Evaluate all starts at lengths one through eight for fixed, all-step and cycling recipes. Verify the refits match the original stored length-seven predictions before comparing. Keep all seeds. The cycling condition uses fewer transition evaluations per update on average and the same set of prefix targets as dense training over a full cycle. This is a test of whether using all labels simultaneously was necessary. It cannot separate extra information from the use of different supervision lengths. The mean of the four prefix losses has the same mathematical form as the dense loss when evaluated at one parameter setting.

If cycling recovers at least 80% of the original gap at length seven, test a mix of short and long completed tasks before paying for dense traces. If any recipe drops sharply on unseen odd lengths, retain that failure.

## Can the two ends use a shared fact instead of a shared internal coordinate?

Use each sender's already trained field readout, pack its four predictions into a canonical byte, and let a receiver decode that byte. Compare the same 12 non-reference directions with the direct learned affine map and the two-hop pivot. Do not use correct labels for packing. The readout is additional work and needs the known field vocabulary. This exercise tests a semantic boundary for structured facts only. It cannot encode uncertainty or solve unknown-schema communication.
