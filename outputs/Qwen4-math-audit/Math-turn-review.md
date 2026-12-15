# What happened in Qwen’s mathematics session

The December 9 Qwen Code Desktop prompt contained five mathematical deliverables and a referee instruction labelled for follow-up. The saved response proposed the correct classification for problem 1 and expanded the polynomial correctly. It introduced a false lemma, marked a proof relying on it as complete, and was still searching for a construction when the user cancelled. Problems 2–5 and the requested referee pass are absent from the saved answer. This turn provides evidence about the first proof and the management of a multi-part request. The other subjects need independent student attempts. Local verification receipt *(separate artifact)*

## Generation and tool use

The native app recorded a user cancellation after **185.5 seconds**. The matching RTX 4060 request had 15,684 input tokens, including 10,478 cached tokens, and generated **11,235 tokens**. The server measured 6.20 seconds of prompt processing and 176.90 seconds of decoding. It advertised 16 tool schemas. The transcript contains one visible text part, zero separate thinking parts and zero tool calls. The running server had thinking off by default. The cancelled message has no client usage breakdown for hidden reasoning. Re-tokenizing its 20,095 visible characters with the local tokenizer produced 11,247 tokens, very close to the recorded generation count. Re-tokenization can segment the same text differently. These measurements place the expense in generating a long visible answer.

## Referee’s findings on the first proof

Line numbers count from “I’ll work through all six prompts systematically,” the start of the saved response.

| Location | Finding |
|---|---|
| Lines 7–50 | The verbal classification excluding residues 3 and 6 modulo 9 is correct. The opening list skips 9, which the later text correctly represents. The factorization, nonnegativity argument and reduction of cubes modulo 3 are valid. |
| Lines 61–75 | The set of possible residues of \(x^2+xy+y^2\) modulo 9 is correct. **52 of the 81 entries** in the printed table are wrong. At \(x=1,y=4\), the table prints 0, while \(1+4+16=21\equiv3\pmod9\). |
| Lines 131–142 | The proposed witness \((2,2,2)\) for 12 gives 0. Qwen caught that mistake. Searching finitely many more triples gives examples and counterexamples to candidate witnesses. It does not certify that 12 is impossible without a bound. |
| Lines 210–244 | The decisive error is the claim that \(3\mid x^2+xy+y^2\) forces \(3\mid x\) and \(3\mid y\). Set \(x=y=1\). The value is 3. These differences come from the allowed original triple \((A,B,C)=(2,1,0)\). Qwen had already printed that same residue and later reused the false implication in the passage ending with a proof-completion mark. |
| Lines 246–292 | The common shift of all three variables really adds \(3q\), where \(q=A^2+B^2+C^2-AB-AC-BC\). Qwen identified cases with \(q=1\) and \(q=3\). Those two values generate all the required families. The saved reply ended before that construction was given. |

## Reference answers

### 1. Which cubic values occur?

**Exactly the nonnegative integers whose residue modulo 9 is 0, 1, 2, 4, 5, 7, or 8 occur.** Put \(s=A+B+C\), \(p=AB+BC+CA\), and \(q=A^2+B^2+C^2-p\). Let \(T=A^2B+A^2C+B^2A+B^2C+C^2A+C^2B\). Distributing gives

\[
s(A^2+B^2+C^2)=A^3+B^3+C^3+T,\qquad sp=T+3ABC.
\]

Subtract to get \(F=A^3+B^3+C^3-3ABC=sq\). Expanding \(s^2\) gives \(q=s^2-3p\). Also \(2q=(A-B)^2+(B-C)^2+(C-A)^2\), by expanding the three squares, so \(F\ge0\).

If \(3\mid F\), then \(3\mid s\). Indeed, \(F\equiv A+B+C\pmod3\), because cubing the residues \(0,1,2\) gives \(0,1,8\), with the same respective residues, and \(3ABC\) vanishes modulo 3. Now \(q=s^2-3p\) is also divisible by 3. Thus the product \(sq\) is divisible by 9. This rules out 3 and 6 modulo 9.

For the converse, direct substitution in \(sq\) gives the following witnesses.

| Target | \((A,B,C)\) | \(s\) | \(q\) |
|---|---|---:|---:|
| \(3k+1,\ k\ge0\) | \((k+1,k,k)\) | \(3k+1\) | 1 |
| \(3k+2,\ k\ge0\) | \((k+1,k+1,k)\) | \(3k+2\) | 1 |
| \(9k,\ k\ge1\) | \((k+1,k,k-1)\) | \(3k\) | 3 |
| \(0\) | \((0,0,0)\) | 0 | 0 |

For the first two rows the three squared differences sum to 2. For the third they sum to 6. Every coordinate shown is nonnegative. Every allowed positive integer lies in one of the first three rows. As a separate arithmetic check, Python evaluated all 729 residue triples modulo 9 and independently checked the explicit witness for each of the 7,779 allowed values from 0 through 10,000. Check results *(separate artifact)*

### 2. Can \(2n\) selected integers avoid every required difference?

**No, for every \(n\ge2\).** Use the \(n+1\) disjoint pairs \((i,i+n+1)\) with \(1\le i\le n+1\). Their first entries lie in \([1,n+1]\), and their second entries lie in \([n+2,2n+2]\). The largest entry fits because \(2n+2\le3n\) exactly when \(n\ge2\). Only \(n\) integers are omitted from \(\{1,\ldots,3n\}\). They can spoil at most \(n\) pairs, leaving an intact pair. Its difference \(n+1\) satisfies \(n<n+1<2n\). This also handles the smallest case \(n=2\). All 22,161 possible selections for \(n=2,\ldots,6\) passed a separate finite check.

### 3. A continuous strictly increasing function with derivative zero almost everywhere

**Yes.** Let \(C\) be the Cantor staircase on \([0,1]\), extended by 0 to its left and 1 to its right. One explicit definition on the middle-thirds Cantor set replaces ternary digits 0 and 2 by binary digits 0 and 1, then extends constantly across each removed interval. The staircase is continuous and nondecreasing. Its derivative is zero off the Cantor set, which has Lebesgue measure zero. [Cantor staircase and the monotone differentiation theorem, §4](https://wiki.epfl.ch/mfg/documents/LectureNotes1.pdf#page=8)

Enumerate all closed dyadic subintervals \([a_j,b_j]\) by increasing level and then left to right, starting with \(j=1\) for \([0,1]\). Define

\[
f(x)=\sum_{j=1}^{\infty}2^{-j} C\!\left(\frac{x-a_j}{b_j-a_j}\right).
\]

The series converges uniformly since its \(j\)-th summand is bounded by \(2^{-j}\). Its sum is continuous, with \(f(0)=0,\ f(1)=1\). For any \(x<y\), choose a full dyadic interval \([a_j,b_j]\) inside \((x,y)\). Its term increases by exactly \(2^{-j}\) from \(x\) to \(y\). Every other term is nondecreasing. Hence \(f(y)>f(x)\).

For a rigorous derivative argument, let \(S_N\) be the partial sum and \(R_N=f-S_N\) the tail. Each of the finitely many terms of \(S_N\) is locally constant off an affine Cantor set, so \(S_N'=0\) almost everywhere. The tail is nondecreasing and has total increment \(2^{-N}\). For a nondecreasing function \(g\), the derivative exists almost everywhere and \(\int_0^1 g'\le g(1)-g(0)\). Apply this to \(f\) and \(R_N\). Wherever the relevant derivatives exist and \(S_N'=0\), we have \(f'=R_N'\). Thus \(0\le\int_0^1 f'\le2^{-N}\) for every \(N\), forcing \(f'=0\) almost everywhere. This tail bound justifies the step that uniform convergence alone would leave open. [Differentiation of monotone functions](https://www2.math.upenn.edu/~cle/notes/lebdiff.pdf#page=7)

### 4. If every proper ideal is finitely generated, is the ring Noetherian?

**Yes.** The whole ring is the principal ideal \((1)\), so every ideal is finitely generated. Independently, \((0)\) is generated by the single element 0. Because \(1\ne0\), it is also proper and is covered by the hypothesis. If Noetherian is defined using the ascending chain condition, take the union \(I\) of an ascending chain. It is an ideal, so it has a finite generating set. Every generator belongs to one of the ideals in the chain, and some single stage contains them all. That stage equals \(I\), so the chain stabilizes. If \(I=(0)\), every stage already equals \((0)\).

### 5. The Lean proof for divisibility by 3

**True.** The residues of a square modulo 3 are 0 and 1. A sum of two such residues can be 0 modulo 3 only when both are 0. The three cases for a base residue show that only a base congruent to 0 can have square congruent to 0.

The accompanying reference proof was compiled on this desktop with **Lean 4.8.0** and the matching Mathlib tag. It imports Mathlib’s natural-number notation and uses Lean’s modular arithmetic lemmas. The proof explicitly splits the possible residues and uses none of the three prohibited shortcuts. Lean exited with code 0 and no diagnostics. Changing the conclusion to assert divisibility of \(b+1\) caused verification to fail. The native app did not submit a Lean proof in the cancelled turn. Checked Lean source *(separate artifact)* · Run the local checker *(separate artifact)* · Compiler receipt *(separate artifact)* · [Pinned Mathlib module](https://github.com/leanprover-community/mathlib4/blob/v4.8.0/Mathlib/Init/Data/Nat/Notation.lean)

### 6. What the referee should have caught

The decisive counterexample was already present in the model’s own work. Once \(x=y=1\) refutes the lemma about divisibility, any later step relying on that lemma must be reopened. Qwen had already written both facts needed for the repair. First, \(3\mid F\) implies \(3\mid s\). Second, \(3\mid s\) implies \(3\mid q\). Their product is divisible by 9. The remaining proof obligation is to give the three infinite witness families and the zero case.

## The next research decision

Keep the next native Desktop experiment focused on whether a second action improves delivered work. Add mathematics to the same fresh-project evaluation as ordinary code repairs, disputed source claims and file tasks. This transcript is exposed development material. Keep new problems, changed premises and grader keys separate by whole problem family.

For the first math comparison, cross **direct versus bounded high thinking** with **a real local checker available versus unavailable**, using the same model, tasks, tool instructions and wall-time ceilings where applicable. Record first-pass proof validity, subproblems completed, time to a checked answer, actual tool results, and avoidable user interventions. Include some tasks whose best answer is a short unaided proof. Preserve a baseline under the ordinary Desktop setup. Introduce teacher examples only after baseline attempts have been recorded.

The first habit to test is trying a small counterexample to a pivotal universal claim, then proving what survives. A Python call can refute the false cubics lemma. A Lean kernel can certify a submitted theorem. A versioned, local theorem index can supply a needed analysis result with its hypotheses. Give the application a short list of outstanding deliverables. If a proof stalls, the student can state the unresolved lemma, finish another part and return with the remaining time. The grader should count only valid completed work.

For teaching, draw tool-use examples from NuminaMath-TIR and formal-proof examples from LeanDojo/Mathlib. Include verified corrections from the student's own development attempts. Use execution and mathematical review to grade correctness. Use human preference pairs to judge whether an explanation was clear, whether the assistant persevered appropriately, and whether the interruption was worthwhile. A repeated conceptual failure with decisive evidence already present is a candidate for weight-level teaching. After a student update, grade fresh self-contained problems both unaided and with the same tools. The standalone checker uses about 135 MiB in the project’s working directory. Connecting a checker to the native agent and measuring transfer are subsequent experiments. This review used zero GPU-rental or hosted-model dollars. [Existing curriculum](../Qwen4-training-data/research-guide.md)
