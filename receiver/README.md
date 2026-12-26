# Did the job survive a lost reply?

A form sent the same request twice. On the first try, the receiver committed a job and exited without sending the receipt. On the second try, the sender expects an answer. Should your workflow create another job?

Try this in an empty folder with Python 3.12 and SQLite 3.24 or newer. Copy [receiver.py](receiver.py) and [test_receiver.py](test_receiver.py) into that folder. The standard library is enough.

```sh
python -B receiver.py
python -B -m unittest -v
```

The first command prints receipts from four fictional deliveries. The second runs eight tests using temporary database files. Neither command starts a server, runs n8n or sends a message.

## Look at the receipt

| Delivery | Expected result |
| --- | --- |
| Blue sends ID `q-14` with topic `Quote` | Job 1, new |
| Blue repeats the ID with topic ` quote ` | Job 1, already recorded |
| Blue uses the same ID for `support` | Conflict. Job 1 stays unchanged |
| Green sends ID `q-14` with topic `support` | Job 2, new |

The example represents each request with a single topic. Only that field allows differences in case and surrounding whitespace. The event ID is case sensitive. The sender name must come from a trusted identity in a real system.

## Where the decision happens

1. Start a write transaction. Two requests cannot both decide that the same key is missing.
2. Try an insert under a unique constraint on the sender and event ID. On a collision read the stored job. Compare the topic before returning its receipt.
3. Return only after the commit. If an exception interrupts the transaction, report a failure. Test the failure before commit separately from a missing reply after commit.

The concurrent tests open eight independent connections to the same file. For eight equivalent requests there should be one new receipt and seven replays. In the mixed case each topic arrives four times. Either topic can win, but a total of four requests must raise a conflict. This is a reason to investigate the sender, even if the first job was already processed.

## Try a change

In a disposable copy replace `UNIQUE(sender, event)` with `UNIQUE(event)`. Before running the tests, predict what will happen to the insert's conflict target. Then change its target to `ON CONFLICT(event)` as well. Watch what happens to the test with two different senders. Restore the original files when you are done.

## Before using the idea in a workflow

This exercise stops at storing a job. An external side effect can still happen twice if the worker loses a reply. Check the destination's own idempotency and reconciliation options. Keep job keys throughout the full retry window, validate all business fields and handle lock timeouts. Replaying an event after deleting its job requires a separate retention policy.

For n8n, [decide what the sender should receive](https://toolstacknotes.com/guides/n8n-webhook-acceptance/?utm_source=github&utm_medium=organic&utm_campaign=replay_lab&utm_content=receiver_01). Test the response on every branch and check which status codes the sender accepts. Admission alone says nothing about whether downstream work finished.

- [SQLite transaction modes](https://sqlite.org/lang_transaction.html)
- [SQLite conflict targets](https://sqlite.org/lang_upsert.html)
- [n8n response node](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.respondtowebhook/)

Tool Stack Notes prepared this exercise with AI assistance and ran the tests locally. All inputs are synthetic.
