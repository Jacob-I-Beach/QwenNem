"""Invented, deterministic documents. No local files, network calls or real permissions."""
import random


def prompts(job, variant="normal"):
    rng = random.Random(372662)
    if job == "permit" or job == "small":
        rows = [f"Register {i:04d}. Locker {rng.randrange(99)}. Depot {rng.choice(['red','blue','green'])}. Closed."
                for i in range(1500 if job == "permit" else 310)]
        rows[21] = "The only signed invoice for the Cedar shipment gives account " + ("PINE." if variant == "edited" else "WILLOW.")
        rows[len(rows)//2] = "Recorded on Monday. Cedar shipment goes to pier KITE. The original crate seal is ALMOND."
        rows[-13] = "Signed correction. Cedar shipment seal changed from ALMOND to SAGE. Destination unchanged."
        questions = ("For the Cedar shipment, give only the pier code.",
                     "From that register, give only the signed account code for the Cedar shipment.",
                     "For that shipment, give the current seal after applying the correction. Code only.")
        expected = ("KITE","PINE" if variant == "edited" else "WILLOW","SAGE")
    else:
        assert job == "museum"
        rows = [f"Frame {i:04d} - section {rng.choice(['oak','birch','cotton'])}, drawer {rng.randrange(37,98)}. Inspection passed."
                for i in range(2240)]
        rows[80] = "Original catalog, Aurora print. Case BLAZE. Curator DOVE."
        rows[len(rows)//3] = "Curator's final correction for Aurora. Case changes to MAPLE. Curator unchanged."
        rows[-65] = "Aurora gallery code is SNOW. Draft proposal to move to case BLAZE was withdrawn."
        questions = ("Give only the Aurora gallery code.", "Give just the final case code for Aurora from that catalog.",
                     "Under the same correction, who is the Aurora curator? Give the code alone.")
        expected = ("SNOW","MAPLE","DOVE")
    messages = [dict(role="system", content="Read the register. Signed corrections supersede originals. Reply with just one requested uppercase code."),
                dict(role="user", content="\n".join(rows + [questions[0]]))]
    return messages, questions, expected


def payload(history):
    return dict(model="inkling2-mini-local", messages=history, tools=[], temperature=0,
                seed=845, max_tokens=1536, reasoning_effort="none", stream=False)


def review(index):
    code = ["LIME","MARBLE"][index]
    header = "\n".join(f"External review {i+index*150}. Item closed." for i in range(112))
    return payload([dict(role="user", content=header + "\nReview tag "+code+". Give only the uppercase tag.")]), code
