# Twitter Thread: Why You Can't Selectively Prune Inscription Data

---

**1/**
"Just prune the inscription data if you don't want it."

I hear this constantly. It sounds reasonable. It's also impossible with Bitcoin Core. Here's why — with the actual source code.

🧵

---

**2/**
Bitcoin Core stores blocks in flat files: blk00000.dat, blk00001.dat, etc. Each file holds up to 128 MiB. Blocks are packed contiguously — no gaps, no padding. Each block is preceded by 8 bytes (network magic + size), then the entire block is written as one blob.

---

**3/**
Here's the actual write function from Bitcoin Core (src/node/blockstorage.cpp):

```
fileout << TX_WITH_WITNESS(block);
```

That single line serializes the ENTIRE block — headers, transactions, AND all witness data — as one contiguous byte stream. There is no separation between "the block" and "the witness."

---

**4/**
The block index (a LevelDB database) stores each block's location as just two numbers:

- Which blk*.dat file (e.g., file 428)
- Byte offset within that file (e.g., position 83,291,648)

That's it. No per-transaction index. No "witness starts here" pointer.

---

**5/**
Here's the problem. Witness data is not appended at the end of the block. It's INTERLEAVED inside each transaction:

[version][marker][flag][inputs][outputs][WITNESS_0][WITNESS_1][locktime]

The witness sits between the outputs and the locktime. You can't cut it out without re-serializing the entire transaction.

---

**6/**
Say block 785,002 contains a 3.9 MB inscription and starts at byte offset 1,228,808. Block 785,003 starts at byte offset 5,210,128 — immediately after.

If you strip the 3.9 MB witness from 785,002, its size shrinks. Block 785,003's index entry now points into garbage. Every block after it is wrong too.

---

**7/**
To selectively prune ONE block's witness data, you'd need to:

1. Re-serialize every transaction in that block
2. Update the block's size header
3. Rewrite the blk*.dat file from that point forward
4. Update every subsequent block's byte offset in LevelDB

For the whole chain? Rewrite 650+ GB.

---

**8/**
Bitcoin Core gives you exactly two options:

-prune=0 → Keep everything forever (650+ GB and growing)
-prune=550 → Delete entire old blocks (~5 GB, but can't serve history to peers)

There is no middle option. No "keep blocks but strip witness." All or nothing.

---

**9/**
Could someone build selective witness pruning? Yes. Two approaches:

A) External tool: read blk*.dat files, strip witnesses, rewrite files, rebuild the index. Works, but requires rewriting the entire blockchain on disk.

B) Store witness data in separate files (wit*.dat). Clean deletion, stable offsets. But requires modifying Core's serialization layer. No one has proposed this.

---

**10/**
The irony: the witness discount (75% cheaper fees) was designed for signatures — 64-73 bytes per input. Inscriptions exploit it to store megabytes of JPEGs at 1/4 the fee rate. The discount that was supposed to make Bitcoin more efficient is what makes data storage economical.

---

**11/**
The deeper irony: OP_RETURN was designed as the "clean" way to put data on-chain. No UTXO entry, fully prunable. But it's capped at 80 bytes by policy.

So inscriptions use the witness instead — no size cap, 75% discount, and the pruning tooling doesn't exist.

---

**12/**
Full deep-dive with the actual Bitcoin Core source code, annotated line by line:

https://txbook.magicinternetmath.com/tools/pruning-explained.html

From "Every Byte Tells a Story" — a free interactive guide to Bitcoin transaction anatomy.
