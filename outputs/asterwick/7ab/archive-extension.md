# Archive follow-up · avoiding duplicate long copies

This is a separate development test after the original 4 GiB refusal and clean restart were observed. Sizing the store by bytes alone leaves two related copies of the first input and no room for the revision. A new build changes how a retained checkpoint is restored. It borrows the buffers and reinserts the original entry on success. That restoration mechanism is common to both conditions. Its isolated speed effect is unknown.

Try the same revised binary twice. Keep every input and the first four jobs of the original replay. In the first pass suppress only optional parking of a history already covered by a compatible, retained prefix, including one currently being restored. Require a matching owner and exact token prefix, at least 32,768 retained positions, at most one intake chunk plus 1,024 trailing positions and at most 10% uncovered. Keep the existing restore validation. Neither changed text nor similarity authorizes reuse. Restrict to a dedicated text worker without persistent cache, other devices or remote workers. In the second pass disable only this admission rule. Launch a fresh worker each time. Keep 4 GiB and the 135,168-position limit fixed. The extra copy is optional, the actual response is always required.

The early amendment must force a new read. With the new rule the next follow-up should recover at least 120,000 positions with the correct answer in less than 30 seconds. Check the original document and the new one again on the experimental route with both versions still eligible. Verify rejection of a nonmatching prefix in the code checks. For each run capture the maximum reported payload size, cache admission decisions, evictions, matching rows, request time and exact responses. Track process memory independently where feasible. A faster stale answer fails. Any unexplained mismatch keeps the method experimental. This test does not evaluate third-party memory pressure or establish a safe retirement policy for a shared service.

The workload and user-facing limitations are described in [the methods](README.md). [CPU source for the narrow decision](coverage.rs). Optional test with a Rust compiler in a throwaway directory.

```sh
rustc --edition 2024 --test coverage.rs -o coverage_test
./coverage_test
```
