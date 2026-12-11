# Universal Binary Language — Public Review

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.23845297.svg)](https://doi.org/10.5281/zenodo.23845297)
[![Public reference tests](https://github.com/saadmasoodalam/ubl-public/actions/workflows/public-conformance.yml/badge.svg?branch=main)](https://github.com/saadmasoodalam/ubl-public/actions/workflows/public-conformance.yml)

**Author / Architect:** Saad Masood  
**ORCID:** https://orcid.org/0009-0005-0796-7198  
**Kernel baseline:** UBL Kernel v1.0.0  
**Runnable archive snapshot:** public-reference-2026-11-14<br>
**Runnable version DOI:** https://doi.org/10.5281/zenodo.24209493<br>
**Original documentation release:** v1.0.0-review<br>
**Original version DOI:** https://doi.org/10.5281/zenodo.23845298<br>
**Concept DOI (all versions):** https://doi.org/10.5281/zenodo.23845297  
**Current research snapshot:** [Paired native efficiency scorecard](MOTOR-EFFICIENCY.md) · [December 3 Zenodo archive](https://doi.org/10.5281/zenodo.24761787)

This repository contains a limited public review package for the **Universal Binary Language (UBL)** kernel. The primary implementation repository remains private.

You can run, inspect and modify the included Python reference. It is an
independent illustration derived from the published contract, with explicit
limits; it is not a release of the private compiler or RTL.

UBL v1.0 defines an 8-bit U-Atom with a seven-bit payload and a Bit-0 memory/persistence routing bit. The public claim is deliberately narrow: ordered U-Atom streams combine deterministic volatile/persistent state routing with occurrence-aware execution identity and a frozen control model.

## Edit your first UBL temperature program

Open `examples/temperature.ubl` in this checkout. It contains two actions in a small educational notation for the public contract.

```text
transient reading
append reading when reading >= 70
```

From the repository directory, run this offline with Python 3.11 or later.

```sh
python -m conformance.program examples/temperature.ubl
```

The default readings are 69, 70 and 71. Change only `70` in the file to `71` and run the same command again.

| Threshold in the file | Emitted bytes | Final current | Alarm ledger |
| --- | --- | --- | --- |
| 70 | `8A 8C 8D 8E 8F` | 71 | `[70, 71]` |
| 71 | `8A 8C 8E 8F` | 71 | `[71]` |

The missing byte is `8D`. Its low bit requested an append of 70. The preceding `8C` still updates the current reading to 70. To check the edit, add `--expect '8A 8C 8E 8F'`. With the original source that check reports the first mismatch at occurrence 3. Try `--readings 125` to see `06 FA 06 FB`, with a separate escape for each literal. Add `--json` for the state after each byte.

The first line applies to every reading. An optional second line applies when the reading reaches its threshold. Either line accepts `transient reading` or `append reading`. Values range from 0 through 127. For example, writing `append reading when reading > 70` produces a line 2 error showing the supported `>=` form. The runner uses the public reference with its illustrative zero seed and emits unframed bytes. The December 3 research snapshot includes this exercise.

## Try it in one minute

Requires **Python 3.11+** and Git. No packages, account, private access or hardware
are required. From a terminal:

```sh
git clone https://github.com/saadmasoodalam/ubl-public.git
cd ubl-public
python -m conformance.demo
```

Use `python3` if that is your Python command. The editable temperature example
updates the current reading with M=0 and appends readings at or above 70 with
M=1. Its default synthetic readings are `20 45 70 75 75 60 125`.
You should see:

```text
Reading  Atom bytes    Current  Alarm ledger
     20  28                 20  []
     45  5A                 45  []
     70  8C 8D              70  [70]
     75  96 97              75  [70, 75]
     75  96 97              75  [70, 75, 75]
     60  78                 60  [70, 75, 75]
    125  06 FA 06 FB       125  [70, 75, 75, 125]
```

Repeated alarms remain separate ledger entries. Value 125 is reserved, so the
example inserts ESC before each literal occurrence. The stream contains 13 atoms,
including those two ESC controls. It does not include transport framing.

Change the inputs and threshold, inspect raw atoms, or run the public tests:

```sh
python -m conformance.demo --readings 69 70 71 --threshold 71
python -m conformance.demo --json
python -m conformance.reference --atoms '21 22 ff 21'
python -m unittest discover -s conformance -p 'test_*.py' -v
```

The changed-threshold example ends with alarm ledger `[71]`.
The raw-atom example ends with ledger `[16,16]` and a cleared current value,
showing that RESET preserves committed history. Read or edit
[conformance/demo.py](conformance/demo.py), inspect the
[reference model](conformance/reference.py), and add a counterexample to the
[public tests](conformance/test_reference.py).

The threshold condition is ordinary Python application code. This example
demonstrates the published state-routing idea; it does not establish novelty,
hardware efficiency, physical persistence, or a general-purpose language runtime.
The model has an unbounded ledger and deliberately leaves unspecified framing
and patch behavior unresolved. Its zero EventID seed and symbolic `None` reset
value are explicit demonstration choices. See [limitations](conformance/GAPS.md).

## December 3 efficiency scorecard

Across three synthetic motor workloads, CPU SHA increased throughput about 3.5× for both native receivers compared with portable fixed-size hashing. UBL touched 400 bytes of processing stack on accelerated x86 and 848 bytes on the emulated fallback. The scorecard reports the conventional results alongside UBL, the executable size cost and the limits of the measurements. [Public scorecard](MOTOR-EFFICIENCY.md)

## November 27 research supplement

[Native execution and practical state-routing validation](NATIVE-EXECUTION-RESEARCH.md) reports bounded native software results, including the original implementation, optional dispatcher and equal-contract packed8 comparison with code-size and wire-density tradeoffs. Private implementations and raw measurements are not included. The independent public lifecycle illustration is runnable with `python -m conformance.lifecycle`; its default alarm ledger is `[90, 91, 90, 91]`. It does not reproduce the native measurements. The previously archived version DOI above still identifies the November 14 ZIP; the November 27 supplement is archived at [10.5281/zenodo.24572207](https://doi.org/10.5281/zenodo.24572207).

## Public material

- [conformance/](conformance/README.md) — runnable public-contract reference, editable example and tests
- [KERNEL-CONTRACT.md](KERNEL-CONTRACT.md) — frozen v1.0 primitive laws
- [VERIFICATION.md](VERIFICATION.md) — formal-verification and cross-runtime validation scope
- [BENCHMARKS.md](BENCHMARKS.md) — published wire-density benchmark evidence
- [HARDWARE-V4.md](HARDWARE-V4.md) — November 2026 FPGA simulation, resource mapping and estimated timing (limits stated)
- [REVIEW.md](REVIEW.md) — questions for external technical reviewers
- [DISCLOSURE.md](DISCLOSURE.md) — public/private boundary
- [CITATION.cff](CITATION.cff) — machine-readable citation metadata

## Public whitepaper

https://dadastore.co/research/papers/ubl-kernel-v1.html

## Citation

For the December 3 scorecard, cite Saad Masood, *UBL Kernel v1.0 — Paired Native Efficiency Scorecard*, version `public-research-2026-12-03` (2026). [Version DOI](https://doi.org/10.5281/zenodo.24761787) · [Tagged release](https://github.com/saadmasoodalam/ubl-public/releases/tag/public-research-2026-12-03)

For the runnable Python reference, cite:

> Masood, Saad. *UBL Kernel v1.0 — Runnable Public-Contract Reference*. Version public-reference-2026-11-14, 2026. Zenodo. https://doi.org/10.5281/zenodo.24209493

The live repository now includes an executable illustration. The archived DOI
below identifies the separate original public-review baseline, not a claim
that the runnable example or its current CI was included in that older archive.

For this exact archived public-review baseline, cite:

> Masood, Saad. *UBL Kernel v1.0 — Public Review and Evidence Baseline*. Version v1.0.0-review, 2026. Zenodo. https://doi.org/10.5281/zenodo.23845298

For references intended to follow the project across future versions, use the concept DOI:

https://doi.org/10.5281/zenodo.23845297

## Feedback requested

Join [UBL GitHub Discussions](https://github.com/saadmasoodalam/ubl-public/discussions) for public technical questions, research feedback, prior art and collaboration. For confidential inquiries see [CONTACT.md](CONTACT.md).


The most useful feedback is technical criticism rather than endorsement. In particular:

- prior art or equivalent architectures
- counterexamples to the state-routing model
- ambiguities in the frozen kernel contract
- failure modes in the EventID / monotonic-ledger separation
- benchmark-methodology weaknesses
- formal-model assumptions that are too strong
- hardware/runtime parity concerns

Relevant backgrounds include embedded systems, FPGA/RTL, protocol design, formal methods/SMT, event sourcing, distributed systems, and systems architecture.

## Scope

This public repository does not publish the private implementation repository. Additional implementation material is withheld unless explicitly released.

The included tests exercise this public Python subset. They do not reproduce
the private cross-runtime suite, hardware experiments, formal solver runs or
historical benchmark measurements described in the review documents.

## Downloaded archives and Zenodo

After downloading and extracting a runnable source ZIP from
[Zenodo record 24209493](https://zenodo.org/records/24209493) or
[GitHub Releases](https://github.com/saadmasoodalam/ubl-public/releases), open a
terminal in the extracted folder and run the same `python -m conformance.demo`
and test commands above. Git is unnecessary for an extracted download.

Zenodo's GitHub integration archives published releases, not each push to
`main`. The October record `23845298` contains six Markdown documents and no
Python source; it remains a valid historical specification archive. The
`public-reference-2026-11-14` snapshot adds runnable code without changing the
frozen kernel. Its version DOI is `10.5281/zenodo.24209493`; the concept DOI
above identifies the version family and resolves to the latest version. The
actual Zenodo ZIP was downloaded: all 19 source/license/metadata/document files
match release commit `4fc309d`, and all 20 tests plus the three examples pass
after extraction without private imports. We do not overwrite the original
archive or assign its DOI to the new files.

[.zenodo.json](.zenodo.json) supplies release-specific archive metadata and
takes precedence over CITATION.cff in Zenodo's GitHub integration. Public source
and documentation in this repository are licensed under **CC BY 4.0**, as chosen
by the author; see [LICENSE](LICENSE). This applies to the public repository
materials, not private repositories or withheld implementation.

If you find a concrete technical issue, please open a GitHub issue and identify the specific rule, assumption, benchmark condition, or failure mode involved.
