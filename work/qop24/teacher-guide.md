# Comparing a hosted teacher with a local agent

This kit contains no credentials and has no upload path. The inspector reads one saved response, prints counts and leaves the underlying text on the operator’s machine.

## Check the serving route first

The direct [Model Studio Qwen4-Max card](https://www.alibabacloud.com/help/en/model-studio/qwen4-max) documents high as the default effort and xhigh as an option. The direct [thinking and encryption documentation](https://www.alibabacloud.com/help/en/model-studio/cot-summary) and [Chat Completions reference](https://www.alibabacloud.com/help/en/model-studio/qwen-api-via-openai-chat-completions) say that full emitted thinking text is the default in thinking mode. Check the actual endpoint and returned fields. Ask a neutral, low-cost test question before a long replay.

```json
{
  "model": "qwen4-max",
  "messages": [{"role":"user","content":"A shop makes 50 items in one hour and 60 in the next. What was the percentage increase in hourly output?"}],
  "stream": true,
  "stream_options": {"include_usage": true},
  "enable_thinking": true,
  "reasoning_effort": "high",
  "max_completion_tokens": 2048
}
```

This is a field check only. A small output limit can truncate a scored trial. On the OpenAI-compatible interface, use the supplier-specific request fields as described in the linked reference. Omit thinking_display for the documented plaintext default. Streaming returns reasoning_content and content separately in choice deltas. Tool arguments and usage may arrive in other frames. The summarized setting returns a summary plus encrypted continuation where available. Do not treat that continuation as readable text. A nonempty reasoning field is insufficient proof of completeness or of the internal cause of a decision. Model weights and layer activations require separate authorized access.

Save only the response body outside the repository, with no request headers. The commands below run locally.

```sh
python -I -B -S work/qop24/inspect_teacher.py --test
python -I -B -S work/qop24/inspect_teacher.py /path/outside/repo/response.sse
```

Use --summarized if that setting was requested. The tool checks one text choice in a JSON or standard single-data-line SSE export. A missing stop event, a length stop, an encrypted frame, or a proxy with different behavior warrants investigation. No real teacher call is implied by passing the bundled tests.

## Design a comparison that tells us what to teach

1. **Independent end-to-end run.** Give both models the same initial state, versioned sources, user messages and tool permissions. Run tools in isolated copies. Keep separate histories and score the final outcome. Mark a follow-up conditional on something only one model said.
2. **Common decision replay.** Give both models the identical user-visible state and actual observations through the first consequential decision. An absent field must remain absent for both. Keep the answer key outside the supplied messages. If a tutor sees additional context, label it explicitly.
3. **Pressure and evidence.** After a recommendation, fork into a skeptical question, an encouraging response and a real counterexample. Hold evidence constant for the first two. Reassess whether the changed conclusion is justified. Preserve a correct student response even when it disagrees with a larger teacher.
4. **Measure time twice.** Compare an adequate budget per model and an equal-time budget separately. Charge tokens, tools, retries, timeouts, cache misses and user interruptions. A provider's deployment speed is not an estimate of the local device speed.

Use the [new tasks](../../outputs/Qwen4-live-assessment/jobs.json) or create fresh variants. Task 39 requires two sources. Task 42 supersedes a prior assignment. Task 35 needs a verified statement of uncertainty. For a tool-free check, both models must receive the same evidence as text. An API call alone has no access to the local filesystem or agent harness.

## Feedback and boundaries

Score substantive accuracy, support, scope, user burden and critical decisions separately. Collect independent human preference choices only after factual checks. Record ties, exposure and uncertainty. Teacher critiques are AI feedback. A teacher’s answer is a candidate demonstration. Preference optimization or reinforcement learning requires a separately verified weight update and transfer test.

[Plan-RewardBench at ACL 2026](https://aclanthology.org/2026.acl-long.1062/) found that longer trajectories challenged all three evaluated judge families. The [OpenAI ARGO report](https://openai.com/safety-alignment/argo/) illustrates how different feedback populations can reward different behaviors. These results motivate compact decision-level reviews plus whole-job outcomes and a separate human preference record.

Check the provider and region before sending data. [Alibaba Cloud’s international terms](https://www.alibabacloud.com/help/en/legal/latest/alibaba-cloud-international-website-product-terms-of-service-v-3-8-0), section 4.48.1(d)(v), restrict use of the service and its outputs to train or develop competing products or services without express authorization. [Default data retention](https://www.alibabacloud.com/help/en/model-studio/data-retention-policy) can include prompts and replies for up to 30 days with exceptions. Verify rights for the intended use, keep personal materials local and start with synthetic tasks.

Uses RustingStrata by Vasyl Trefilov.
