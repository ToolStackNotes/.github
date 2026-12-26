# Reproduce the batch and split tests

Use a current Node.js LTS release. The example contains two JavaScript steps from the [published sample workflow](https://toolstacknotes.com/downloads/n8n-request-replays.json). The included JSON file fixes the exact input for the exercise. You can run it offline.

1. Read `n8n-request-replays.json` and `check.mjs`. The checker runs the two included JavaScript steps in memory.
2. From the repository root run `node exercise/check.mjs`. If you are already in this directory run `node check.mjs`. No packages or configuration are required.
3. Check the counts below. A failed assertion gives a nonzero exit status.

| Test | Expected |
| --- | ---: |
| Orders of seven distinct rows | 5,040 |
| Rows routed per complete batch | 2 |
| Duplicate rows per complete batch | 1 |
| Rows held per complete batch | 4 |
| Orders with a single break, six break positions per order | 30,240 |
| Split batches where both conflicting rows would be routed | 13,440 |
| Split batches where both repetitions of the sales request would be routed | 13,440 |

In 5,376 tests both failures occurred together. The two rows for each affected ID landed on opposite sides of the break. For two specified rows there are 21 possible pairs of positions. A break after position three separates them in 3 × 4 = 12 cases. For the six possible break positions, the counts total 6 + 10 + 12 + 12 + 10 + 6 = 56. Each separated pair of positions corresponds to 2 × 5! orders. The total is 56 × 240 = 13,440.

## What the numbers mean

The 5,040 permutations reorder seven input rows. Each ordering has six possible breaks between consecutive rows. The checker runs both halves separately and compares them with the full batch. These are exhaustive counts for this fixture. Actual retry patterns can be very different.

## Before running a different example

The checker verifies the reviewed fixture before running it. Only Windows line endings are normalized. If the check fails, restore the bundled sample. Never paste unknown workflow code into the script.

A local check can show what the JavaScript steps decide. It cannot demonstrate exactly-once delivery to an external service.


[See the expected n8n output and walk through the example](https://toolstacknotes.com/guides/n8n-request-replays/?utm_source=github&utm_medium=organic&utm_campaign=replay_lab&utm_content=exercise).
