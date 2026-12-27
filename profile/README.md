# Tool Stack Notes

We build small tests for teams choosing automation and AI tools. Each one starts with a decision you can check against sample data.

## What does one accepted AI answer cost?

A lower API bill can cost more after editing. [Try the offline calculator](https://github.com/ToolStackNotes/.github/tree/main/accepted-answer-cost) with two fictional batches of 100 answers. Change the hourly review rate and see why the cheaper batch switches between $10.47 and $10.48 per hour.

## Can a retry send a customer to two queues?

Try [seven fictional form submissions](https://toolstacknotes.com/guides/n8n-request-replays/?utm_source=github&utm_medium=organic&utm_campaign=replay_lab&utm_content=org_readme). The n8n example runs manually. It uses no credentials, sends no messages and makes no network requests.

| Incoming rows | Expected result in the same batch |
| --- | --- |
| `demo-201` arrives with `Quote`, then `  quote ` | One for sales and one duplicate |
| `demo-202` requests support | One for support |
| `demo-203` appears with two different topics | Hold both rows for review |
| One row has no ID and another has an unknown topic | Hold both rows for review |

## Does input order matter?

We ran the two JavaScript steps locally in Node.js with all 5,040 orderings. Every order yielded two ready rows, one duplicate and four rows for manual review. The two ready IDs always reached the same queues.

## What changes between runs?

Put a break after any row and run the halves independently. In 13,440 of the 30,240 possible order-and-break combinations, the two `demo-203` rows fell into separate runs. Both passed. One run picked sales and the other picked support. These counts describe the exercise. Production rates depend on actual delivery patterns.

For repeated deliveries across runs, store the source, event ID and normalized request. Claim the source and ID together in a single database operation before dispatch. If the same ID comes back with a different request, flag the conflict for review. If the destination accepted the request but its reply got lost, retry with the same idempotency key at that destination.

[Reproduce the tests](https://github.com/ToolStackNotes/.github/tree/main/exercise) with Node.js. The tests call the sample code locally. They do not start n8n or contact a CRM.

## What if the delivery runs twice?

[Try the Python inbox example](https://github.com/ToolStackNotes/.github/tree/main/receiver). Eight copies of the same event arrive at once. Exactly one creates a job. Another test ends a process after the commit, then sends the same request again. Compare the two receipts in a temporary SQLite database.

We used AI assistance to prepare this exercise and verified the counts locally.

