"""From-scratch causal LM experiment on shortcut learning. Requires NumPy and PyTorch 2.x."""

import argparse
import hashlib
import itertools
import json
import math
import platform
import time
from pathlib import Path

import numpy as np
import torch
from torch import nn
from torch.nn import functional as F


NAMES = ("Ada", "Ben", "Cleo", "Dana", "Eli", "Faye", "Gus", "Hana", "Ivo", "Jules", "Kai", "Liv")
ROOMS = ("red", "blue", "green", "gold")
VOCAB = ("<start>", "sign", "where", "answer", "<end>") + NAMES + ROOMS
BOS, SIGN, ASK, ANSWER, EOS = range(5)
NAME = len(VOCAB) - len(NAMES) - len(ROOMS)
ROOM = len(VOCAB) - len(ROOMS)
HINT_POS, QUERY_POS, ANSWER_MARK, TARGET_POS = 10, 12, 13, 14
LENGTH = 16
ARMS = ("shuffle", "matched", "paired")
SPLIT_SEED = 681091


def split_worlds():
    # A world is canonical: each of four rooms has exactly one named person.
    worlds = np.array(list(itertools.permutations(range(len(NAMES)), len(ROOMS))), dtype=np.int16)
    order = np.random.default_rng(SPLIT_SEED).permutation(len(worlds))
    tenth = len(order) // 10
    return {"dev": worlds[order[:tenth]], "test": worlds[order[tenth:2*tenth]], "train": worlds[order[2*tenth:]]}


def encode(worlds, answers, hints, rng):
    count = len(worlds)
    rows = np.empty((count, LENGTH), dtype=np.int16)
    order = np.argsort(rng.random((count, len(ROOMS))), axis=1)
    rows[:, 0] = BOS
    rows[:, 1:9:2] = NAME + np.take_along_axis(worlds, order, axis=1)
    rows[:, 2:9:2] = ROOM + order
    rows[:, 9], rows[:, 11], rows[:, ANSWER_MARK], rows[:, -1] = SIGN, ASK, ANSWER, EOS
    rows[:, HINT_POS] = ROOM + hints
    rows[:, QUERY_POS] = NAME + worlds[np.arange(count), answers]
    rows[:, TARGET_POS] = ROOM + answers
    return rows


def other_room(rooms, rng):
    return (rooms + rng.integers(1, len(ROOMS), len(rooms))) % len(ROOMS)


def training_block(pool, batch, steps, seed, block, cue):
    """Create one shared corpus window and three permutations of its row IDs."""
    rng = np.random.default_rng([seed, block, 389])
    groups = batch * steps // 4
    half = groups // 2
    # Couple the (sign, changed answer) stratum across two different optimizer steps.
    # This lets the matched arm exchange the second twins without changing stratum counts.
    mirrors = half + rng.permutation(half)
    partners = np.empty(groups, dtype=np.int64)
    partners[:half] = mirrors
    partners[mirrors] = np.arange(half)

    def mirror(values):
        result = np.empty(groups, dtype=values.dtype)
        result[:half] = values
        result[mirrors] = values
        return result

    base = rng.integers(0, len(ROOMS), half)
    first, second = mirror(base), mirror(other_room(base, rng))
    hints = first if cue == "shortcut" else mirror(rng.integers(0, len(ROOMS), half))
    world_ids = rng.integers(len(pool), size=groups)
    # The designated replacement in the matched arm must come from another world.
    clash = world_ids[mirrors] == world_ids[:half]
    world_ids[mirrors[clash]] = (world_ids[mirrors[clash]] + rng.integers(1, len(pool), np.sum(clash))) % len(pool)
    worlds = pool[world_ids]
    original = encode(worlds, first, hints, rng)
    changed = original.copy()
    changed[:, QUERY_POS] = NAME + worlds[np.arange(groups), second]
    changed[:, TARGET_POS] = ROOM + second
    filler_answers = rng.integers(len(ROOMS), size=2 * groups)
    filler_hints = filler_answers if cue == "shortcut" else rng.integers(len(ROOMS), size=2 * groups)
    fillers = encode(pool[rng.integers(len(pool), size=2 * groups)], filler_answers, filler_hints, rng)

    corpus = np.empty((groups, 4, LENGTH), dtype=np.int16)
    corpus[:, 0], corpus[:, 1] = original, changed
    corpus[:, 2:] = fillers.reshape(groups, 2, LENGTH)
    paired = np.arange(groups * 4).reshape(groups, 4)
    matched = paired.copy()
    matched[:, 1] = paired[partners, 1]
    orders = {"paired": paired.reshape(steps, batch), "matched": matched.reshape(steps, batch),
              "shuffle": rng.permutation(groups * 4).reshape(steps, batch)}
    return corpus.reshape(-1, LENGTH), orders


def evaluation_rows(pool, count, split):
    rng = np.random.default_rng(61455 if split == "dev" else 319429)
    worlds = pool[rng.choice(len(pool), size=count, replace=False)]
    labels = rng.permutation(np.arange(count) % len(ROOMS))
    agree = encode(worlds, labels, labels, rng)
    conflict = agree.copy()
    conflict[:, HINT_POS] = ROOM + other_room(labels, rng)
    return np.stack([agree, conflict])


def render(rows, layout, fact_distance=1):
    if fact_distance == 2:
        rows = rows.copy()
        rows[..., 1:9] = rows[..., [1, 3, 2, 4, 5, 7, 6, 8]]
    if layout == "key-last":
        # Preserve all tokens and their counts. Put the queried name next to its response,
        # mirroring the name-room adjacency in every fact at the start of this record.
        rows = rows.copy()
        rows[..., [QUERY_POS, ANSWER_MARK]] = rows[..., [ANSWER_MARK, QUERY_POS]]
    return rows


class Block(nn.Module):
    def __init__(self, width, heads):
        super().__init__()
        self.heads = heads
        self.attn_norm = nn.LayerNorm(width)
        self.qkv = nn.Linear(width, 3 * width)
        self.out = nn.Linear(width, width)
        self.ff_norm = nn.LayerNorm(width)
        self.ff = nn.Sequential(nn.Linear(width, 4 * width), nn.GELU(), nn.Linear(4 * width, width))

    def forward(self, x):
        batch, length, width = x.shape
        qkv = self.qkv(self.attn_norm(x)).reshape(batch, length, 3, self.heads, width // self.heads)
        q, k, v = qkv.permute(2, 0, 3, 1, 4).unbind(0)
        attn = F.scaled_dot_product_attention(q, k, v, is_causal=True)
        x = x + self.out(attn.transpose(1, 2).reshape(batch, length, width))
        return x + self.ff(self.ff_norm(x))


class Model(nn.Module):
    def __init__(self, width, heads, layers, neighbors=False, lag=1):
        super().__init__()
        self.neighbors = neighbors
        self.lag = lag
        self.token = nn.Embedding(len(VOCAB), width)
        self.position = nn.Embedding(LENGTH - 1, width)
        self.blocks = nn.Sequential(*(Block(width, heads) for _ in range(layers)))
        self.norm = nn.LayerNorm(width)
        for module in self.modules():
            if isinstance(module, (nn.Linear, nn.Embedding)):
                nn.init.normal_(module.weight, std=0.02)
                if isinstance(module, nn.Linear):
                    nn.init.zeros_(module.bias)

    def forward(self, tokens):
        pos = torch.arange(tokens.size(1), device=tokens.device)
        x = self.token(tokens)
        if self.neighbors:
            offset = min(self.lag, tokens.size(1))
            previous = F.pad(x[:, :-offset], (0, 0, offset, 0))
            x = (x + previous) * (2 ** -0.5)
        x = x + self.position(pos)
        return F.linear(self.norm(self.blocks(x)), self.token.weight)


@torch.inference_mode()
def predict_rooms(model, rows, device):
    model.eval()
    picks, nlls = [], []
    for batch in rows.split(128):
        # The answer and end marker are absent from the input.
        logits = model(batch[:, :TARGET_POS].to(device))[:, -1].float().cpu()
        picks.append(logits[:, ROOM:ROOM+len(ROOMS)].argmax(-1) + ROOM)
        nlls.append(F.cross_entropy(logits, batch[:, TARGET_POS], reduction="none"))
    return torch.cat(picks), torch.cat(nlls).mean().item()


def evaluate(model, rows, device):
    (good, good_nll), (bad, bad_nll) = [predict_rooms(model, condition, device) for condition in rows]
    target = rows[0, :, TARGET_POS]
    prop = lambda mask: mask.float().mean().item()
    return {"agree_acc": prop(good == target), "conflict_acc": prop(bad == target),
            "follows_false_hint": prop(bad == rows[1, :, HINT_POS]), "both_correct": prop((good == target) & (bad == target)),
            "prediction_flip": prop(good != bad), "agree_answer_nll": good_nll, "conflict_answer_nll": bad_nll}


def run_arm(args, pools, evaluation, device, seed, arm):
    torch.manual_seed(seed)
    model = Model(args.width, args.heads, args.layers, args.neighbors, args.lag).to(device)
    optimizer = torch.optim.AdamW(model.parameters(), lr=args.lr, betas=(0.9, 0.98), weight_decay=0.01)
    bf16 = device.type == "cuda" and torch.cuda.is_bf16_supported()
    digest = hashlib.sha256()
    history = []
    step = 0
    started = time.perf_counter()

    def measure():
        history.append({"step": step, **evaluate(model, evaluation, device)})

    measure()
    for block in range(args.blocks):
        corpus, orders = training_block(pools["train"], args.batch, args.steps_per_block, seed, block, args.cue)
        corpus = render(corpus, args.layout, args.fact_distance)
        digest.update(corpus.astype("<i2", copy=False).tobytes())
        batches = torch.from_numpy(corpus[orders[arm]].astype(np.int64)).to(device)
        model.train()
        for batch in batches:
            optimizer.zero_grad(set_to_none=True)
            with torch.autocast(device_type=device.type, dtype=torch.bfloat16, enabled=bf16):
                logits = model(batch[:, :-1])
                targets = batch[:, 1:].reshape(-1)
                if args.answer_weight == 1:
                    loss = F.cross_entropy(logits.flatten(0, 1), targets)
                else:
                    token_losses = F.cross_entropy(logits.flatten(0, 1), targets, reduction="none").view_as(batch[:, 1:])
                    extra = args.answer_weight - 1
                    loss = (token_losses.sum() + extra * token_losses[:, TARGET_POS - 1].sum()) / (len(batch) * (LENGTH - 1 + extra))
            loss.backward()
            nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            optimizer.step()
            step += 1
        if (block + 1) % args.eval_every == 0 or block + 1 == args.blocks:
            measure()
    seconds = time.perf_counter() - started
    tokens = step * args.batch * (LENGTH - 1)
    auc = sum((b["step"] - a["step"]) * (a["conflict_acc"] + b["conflict_acc"]) / 2
              for a, b in zip(history, history[1:])) / step
    info = {"arm": arm, "seed": seed, "parameters": sum(p.numel() for p in model.parameters()),
            "training_tokens": tokens, "steps": step, "elapsed_seconds": seconds, "end_to_end_tokens_per_sec": tokens / seconds,
            "corpus_sha256": digest.hexdigest(), "conflict_auc": auc, "history": history}
    if args.save_models:
        config = {key: getattr(args, key) for key in ("width", "heads", "layers", "neighbors", "lag")}
        torch.save({"state": model.cpu().state_dict(), "config": config, "vocab": list(VOCAB), "layout": args.layout, "fact_distance": args.fact_distance}, args.out / f"{seed}-{arm}.pt")
    print(f"seed {seed:4d}  {arm:7s}  agree {history[-1]['agree_acc']:.1%}  conflict {history[-1]['conflict_acc']:.1%}  "
          f"conflict AUC {auc:.3f}  {seconds:.1f}s", flush=True)
    return info


def check(pools):
    raw = [set(map(tuple, pool)) for pool in pools.values()]
    assert sum(map(len, raw)) == len(set.union(*raw)) == math.perm(len(NAMES), len(ROOMS))
    batch, steps = 32, 16
    for cue in ("shortcut", "independent"):
        corpus, orders = training_block(pools["train"], batch, steps, 17, 0, cue)
        ids = np.arange(len(corpus))
        for order in orders.values():
            assert np.array_equal(np.sort(order.ravel()), ids)
        for row in corpus:
            facts = dict(zip(row[1:9:2], row[2:9:2]))
            assert facts[row[QUERY_POS]] == row[TARGET_POS]
        differences = corpus[::4] != corpus[1::4]
        assert np.all(differences.sum(1) == 2) and np.all(differences[:, [QUERY_POS, TARGET_POS]])
        if cue == "shortcut":
            assert np.mean(corpus[:, HINT_POS] == corpus[:, TARGET_POS]) == 0.75
        for paired, matched in zip(orders['paired'], orders['matched']):
            assert not set(paired[1::4]) & set(matched[1::4])
            assert np.array_equal(corpus[paired][:, [HINT_POS,TARGET_POS]], corpus[matched][:, [HINT_POS,TARGET_POS]])
    for split in ("dev", "test"):
        agree, conflict = evaluation_rows(pools[split], 192, split)
        assert np.all((agree != conflict).sum(1) == 1)
        assert np.all(conflict[:, HINT_POS] != conflict[:, TARGET_POS])
        key_last = render(agree, "key-last")
        assert np.array_equal(np.sort(key_last, axis=1), np.sort(agree, axis=1))
        assert np.array_equal(key_last[:, ANSWER_MARK], agree[:, QUERY_POS])
        for row in np.concatenate((agree, conflict)):
            prefix = row[:TARGET_POS]
            facts = dict(zip(prefix[1:9:2], prefix[2:9:2]))
            assert facts[prefix[QUERY_POS]] == row[TARGET_POS]
    torch.manual_seed(280)
    batch = torch.tensor(agree[:4, :-1].astype(np.int64))
    for neighbors, lag in ((False, 1), (True, 1), (True, 2)):
        model = Model(32, 2, 2, neighbors, lag).eval()
        with torch.inference_mode():
            target_logits = model(batch)[:, TARGET_POS - 1]
            torch.testing.assert_close(target_logits, model(batch[:, :TARGET_POS])[:, -1], atol=1e-5, rtol=1e-5)
            torch.testing.assert_close(target_logits[:1], model(batch[:1])[:, TARGET_POS - 1], atol=1e-5, rtol=1e-5)
    print("Checks passed: disjoint worlds, exact permutations, matched steps, cue interventions, lookup oracle, causal and independent examples.")


def load_checkpoint(path):
    checkpoint = torch.load(path, map_location="cpu", weights_only=True)
    if checkpoint["vocab"] != list(VOCAB):
        raise ValueError("Checkpoint vocabulary differs from this generator.")
    model = Model(**checkpoint["config"])
    model.load_state_dict(checkpoint["state"])
    model.eval()
    return model, checkpoint.get("layout", "marker-last"), checkpoint.get("fact_distance", 1)


def demo(path, pools):
    model, layout, distance = load_checkpoint(path)
    with torch.inference_mode():
        for condition in render(evaluation_rows(pools["dev"], 1, "dev"), layout, distance):
            row = condition[0]
            prefix = torch.tensor(row[:TARGET_POS], dtype=torch.long)[None, :]
            choice = model(prefix)[0, -1, ROOM:].argmax().item()
            print(" ".join(VOCAB[i] for i in row[:TARGET_POS]), "=>", ROOMS[choice], "(correct", VOCAB[row[TARGET_POS]] + ")")


def spacing_probe(path, pools):
    model, layout, _ = load_checkpoint(path)
    base = evaluation_rows(pools["dev"], 512, "dev")
    original = render(base, layout, 1)
    # In groups of two facts, put both names first, then their respective rooms.
    # Every name and its room are now separated by two positions. Query format is fixed.
    spaced = render(base, layout, 2)
    for row in spaced[0]:
        facts = dict(zip(row[[1, 2, 5, 6]], row[[3, 4, 7, 8]]))
        query_index = ANSWER_MARK if layout == "key-last" else QUERY_POS
        assert facts[row[query_index]] == row[TARGET_POS]
    result = {}
    for label, rows in (("original", original), ("spaced", spaced)):
        result[label] = evaluate(model, torch.from_numpy(rows.astype(np.int64)), torch.device("cpu"))
    return result


def fact_probe(path, pools):
    model, layout, distance = load_checkpoint(path)
    dev = pools['dev']
    held_out = set(map(tuple, dev))
    _, candidates = evaluation_rows(dev, len(dev), 'dev')
    before, after = [], []
    rng = np.random.default_rng(8710)
    for row in candidates:
        old, sign = row[TARGET_POS] - ROOM, row[HINT_POS] - ROOM
        fact_rooms = row[2:9:2] - ROOM
        world = (row[1:9:2] - NAME)[np.argsort(fact_rooms)]
        for new in rng.permutation(len(ROOMS)):
            if new == old or new == sign:
                continue
            swapped = world.copy()
            swapped[[old, new]] = world[[new, old]]
            if tuple(swapped) not in held_out:
                continue
            edit = row.copy()
            original_pos, new_pos = [2 + 2 * int(np.flatnonzero(fact_rooms == room)[0]) for room in (old, new)]
            edit[[original_pos, new_pos]] = row[[new_pos, original_pos]]
            edit[TARGET_POS] = ROOM + new
            assert dict(zip(edit[1:9:2], edit[2:9:2]))[edit[QUERY_POS]] == edit[TARGET_POS]
            before.append(row)
            after.append(edit)
            break
    scores = []
    for group in (before, after):
        rows = torch.from_numpy(render(np.array(group), layout, distance).astype(np.int64))
        guesses, _ = predict_rooms(model, rows, torch.device('cpu'))
        scores.append(guesses == rows[:, TARGET_POS])
    return {'eligible_edits': len(before), 'both_answers_correct': (scores[0] & scores[1]).float().mean().item()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--demo", type=Path, metavar="CHECKPOINT")
    parser.add_argument("--spacing-probe", type=Path, metavar="CHECKPOINT", help="Evaluate a fixed checkpoint on a changed fact layout on 512 development worlds")
    parser.add_argument("--fact-probe", type=Path, metavar="CHECKPOINT", help="Swap true room assignments while holding a wrong sign and query fixed on development worlds")
    parser.add_argument("--out", type=Path, help="New directory for raw results and optional final weights")
    parser.add_argument("--seeds", nargs="+", type=int, default=[17])
    parser.add_argument("--arms", nargs="+", choices=ARMS, default=list(ARMS))
    parser.add_argument("--cue", choices=["shortcut", "independent"], default="shortcut")
    parser.add_argument("--layout", choices=["marker-last", "key-last"], default="marker-last", help="Last token before the correct room")
    parser.add_argument("--fact-distance", type=int, choices=[1, 2], default=1, help="Use adjacent name-room facts (1) or paired columns (2) in both training and evaluation")
    parser.add_argument("--neighbors", action="store_true", help="Sum current and previous token embeddings with 1/sqrt(2) scaling before adding position")
    parser.add_argument("--lag", type=int, choices=(1, 2), default=1, help="Distance of the earlier token used with --neighbors")
    parser.add_argument("--split", choices=["dev", "test"], default="dev")
    parser.add_argument("--eval-size", type=int, default=512)
    parser.add_argument("--blocks", type=int, default=16)
    parser.add_argument("--steps-per-block", type=int, default=32)
    parser.add_argument("--eval-every", type=int, default=2, help="Evaluate every N blocks and on the final block")
    parser.add_argument("--batch", type=int, default=32)
    parser.add_argument("--width", type=int, default=64)
    parser.add_argument("--heads", type=int, default=4)
    parser.add_argument("--layers", type=int, default=2)
    parser.add_argument("--lr", type=float, default=0.002)
    parser.add_argument("--answer-weight", type=float, default=1, help="Relative next-token loss weight on the correct room; 14 gives it half the total weight")
    parser.add_argument("--device", choices=("cpu", "cuda", "auto"), default="auto")
    parser.add_argument("--threads", type=int, default=2)
    parser.add_argument("--save-models", action="store_true")
    args = parser.parse_args()
    pools = split_worlds()
    if args.check:
        check(pools)
        return
    if args.demo:
        demo(args.demo, pools)
        return
    if args.spacing_probe:
        torch.set_num_threads(args.threads)
        print(json.dumps(spacing_probe(args.spacing_probe, pools), indent=2))
        return
    if args.fact_probe:
        torch.set_num_threads(args.threads)
        print(json.dumps(fact_probe(args.fact_probe, pools), indent=2))
        return
    if args.out is None:
        parser.error("Specify --out NEW_DIRECTORY for a training run.")
    if min(args.batch, args.width, args.heads, args.layers, args.blocks, args.steps_per_block, args.eval_every, args.threads) <= 0:
        parser.error("Batch and model dimensions, block settings, and thread count must be positive.")
    if args.batch % 4 or args.steps_per_block % 2 or args.width % args.heads:
        parser.error("Batch must be divisible by 4, steps per block by 2, and width by heads.")
    if not 1 <= args.eval_size <= len(pools[args.split]) or not math.isfinite(args.lr) or args.lr <= 0:
        parser.error("Choose a valid evaluation size and a positive, finite learning rate.")
    if not math.isfinite(args.answer_weight) or args.answer_weight <= 0:
        parser.error("Answer weight must be positive and finite.")
    if min(args.seeds) < 0 or len(args.seeds) != len(set(args.seeds)) or len(args.arms) != len(set(args.arms)):
        parser.error("Use distinct arms and distinct nonnegative seeds.")
    if args.lag != 1 and not args.neighbors:
        parser.error("Use --neighbors when requesting a different lag.")
    device = torch.device("cuda" if args.device == "auto" and torch.cuda.is_available() else "cpu" if args.device == "auto" else args.device)
    if device.type == "cuda" and not torch.cuda.is_available():
        parser.error("This PyTorch installation cannot use CUDA.")
    torch.set_num_threads(args.threads)
    args.out.mkdir(parents=True, exist_ok=False)
    evaluation = torch.from_numpy(render(evaluation_rows(pools[args.split], args.eval_size, args.split), args.layout, args.fact_distance).astype(np.int64))
    metadata = {"settings": {k: str(v) if isinstance(v, Path) else v for k,v in vars(args).items()},
                "torch": str(torch.__version__), "numpy": np.__version__, "python": platform.python_version(),
                "device": torch.cuda.get_device_name(device) if device.type == "cuda" else "cpu", "split_seed": SPLIT_SEED,
                "split_sizes": {key: len(value) for key, value in pools.items()},
                "eval_sha256": hashlib.sha256(evaluation.numpy().astype("<i2").tobytes()).hexdigest()}
    (args.out / "config.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    for seed in args.seeds:
        for arm in args.arms:
            result = run_arm(args, pools, evaluation, device, seed, arm)
            (args.out / f"{seed}-{arm}.json").write_text(json.dumps(result, indent=2, allow_nan=False), encoding="utf-8")


if __name__ == "__main__":
    main()
