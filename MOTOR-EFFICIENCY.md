# UBL motor telemetry efficiency scorecard

Saad Masood · Revised December 11, 2026 · UBL Kernel v1.0.0 · Public research report (Class P) · CC BY 4.0

**In the December 3 study, using a fixed-size hash increased native motor-processing throughput in both implementations.** Across three inputs, UBL processed 10.15–10.63% more decisions per second and the conventional packed-byte implementation processed 9.02–10.21% more. When both implementations used the same hash method, all six intervals for the throughput difference included zero. This experiment leaves their relative speed unresolved.

## December 11 update: CPU SHA and processing stack

On three 1,000-decision motor inputs, CPU SHA instructions increased throughput over portable fixed-size hashing by **3.50–3.51× for UBL** and **3.52–3.53× for the conventional receiver**. This separate timing study used an Intel Xeon host and GCC 13.3.0. With acceleration enabled on both receivers, one of the three paired comparison intervals included parity. These measurements cannot establish a speed advantage from the position of the action bit.

| Hash path | UBL linked text | Conventional linked text | UBL observed stack depth | Conventional observed stack depth |
|---|---:|---:|---:|---:|
| Portable fixed-size | 9,116 B | 8,652 B | 848 B | 864 B |
| CPU acceleration active | 9,876 B | 9,412 B | 400 B | 416 B |
| Same executable on emulated older x86 | 9,876 B | 9,412 B | 848 B | 864 B |

A separate Linux x86-64 study using GCC 13.3.0 measured the deepest stack write during motor processing. The three inputs and two stack fill patterns agreed for every configuration. All 24 complete traces matched the independent reference. Streaming used 784 bytes in both receivers. The measurements exclude input storage, caller-owned results and file I/O. Untouched stack reservations and interrupt handling can require additional space.

For deployment, the fallback matters: a UBL executable that touched 400 bytes with acceleration touched 848 bytes on emulated older x86. Fallback throughput, device-wide worst-case stack and physical energy remain unmeasured.

## December 3 study: what was timed

One decision consumes a synthetic temperature and current reading. Over 1,000 decisions each implementation made 2,000 transient updates and recorded the same 32 trips and 32 recoveries in order. Both computed the same SHA-256 occurrence history. The experiment compared streaming and fixed-size ways to compute that hash within each implementation.

We measured warm, in-memory native execution on one pinned logical CPU on a virtualized AMD EPYC 9V74 Linux host using GCC 14.2.0. The timer included state initialization, decisions, framing, state updates and hashing. File access, process startup, verification and printing took place outside the timed interval. Each of the three fixed inputs ran in all four configurations, with balanced run order and two warmups per batch. The 960 batches contained 15,360 timed workloads of 1,000 decisions. An independent reference checked every occurrence before timing. Every timed run reached its expected final state.

### Throughput

Values are millions of decisions per second, calculated from the median batch time for each input and configuration.

| Input | UBL streaming | UBL fixed-size | Conventional streaming | Conventional fixed-size |
| --- | ---: | ---: | ---: | ---: |
| A | 1.454 | 1.620 | 1.466 | 1.622 |
| B | 1.488 | 1.628 | 1.465 | 1.607 |
| C | 1.470 | 1.615 | 1.462 | 1.595 |

The next table uses paired measurements within the same round. Values are percentage changes in throughput, followed by the uncertainty interval. Positive values favor the first option named. Pairing is why the estimates can differ from ratios of the displayed throughput medians.

| Input | Fixed-size vs streaming on UBL | Fixed-size vs streaming on conventional | UBL vs conventional with streaming | UBL vs conventional with fixed-size |
| --- | ---: | ---: | ---: | ---: |
| A | +10.63 [+7.88, +12.96] | +9.89 [+7.06, +17.70] | −0.70 [−3.73, +2.68] | −0.44 [−3.03, +4.55] |
| B | +10.15 [+8.26, +14.37] | +10.21 [+7.39, +13.20] | +1.41 [−4.37, +6.71] | +2.12 [−2.36, +5.01] |
| C | +10.31 [+7.23, +13.00] | +9.02 [+3.99, +11.71] | +1.02 [−4.60, +3.17] | +1.75 [−1.48, +6.52] |

The prespecified comparison used 20 cycles of four order-balanced rounds per input. Within each cycle we took the geometric mean of the four paired ratios. We report the median cycle ratio and the fourth and seventeenth ordered ratios as interval endpoints. Nominal simultaneous coverage across all twelve comparisons is at least 96.9% under the assumption of independent cycles with a common median for each comparison. Shared-host scheduling can affect that assumption. Repetitions quantify variation within this session. Generalization to different machines and applications requires additional evidence.

## Costs and limits

| Measure | Finding |
| --- | --- |
| CPU instructions | In a separate GCC 13.3.0 instruction-count study on the same three inputs, fixed-size hashing reduced guest instructions by about 9.26% on UBL and 9.18% on the comparator. |
| Executable size | On the timing host, UBL executable code grew from 8,270 to 8,542 bytes (+272). Conventional code grew from 7,782 to 8,062 bytes (+280). |
| Working memory and storage | Both used a 320-byte state context, a six-byte output buffer and a 256-slot ledger. Each accepted event used one byte of ledger payload. The December 11 update above reports observed processing stack depth for each hash path. |
| Wire traffic | Both emitted 2,435, 2,437 and 2,438 bytes on inputs A, B and C respectively, including frames and escapes. |
| Energy | Joules per 1,000 decisions remain unmeasured. The host exposed no energy counter. |
| Separate hardware evidence | In a 64-slot RTL telemetry simulation both designs updated accepted ordinary data on its sampling edge. A separate eight-seed FPGA routing study estimated mean maximum clocks of 163.4 MHz for UBL and 185.3 MHz for the comparator. Each mapped to 59 LUTs, 41 flip-flops and one block RAM in that study. Physical device speed and energy remain open. |

## What readers can run

From the extracted release or repository root, run the editable public temperature program with Python 3.11 or later.

```sh
python -m conformance.program examples/temperature.ubl --expect '8A 8C 8D 8E 8F'
```

The program finishes with current reading 71 and alarm ledger `[70, 71]`. Change the threshold in the source and inspect which append disappears. The public package provides independent behavior examples and 31 tests. The timing tables are author-reported measurements of private native implementations. Reproducing the timings requires those implementations and their benchmark inputs. [Public quick start](README.md#edit-your-first-ubl-temperature-program)
