# What does one accepted AI answer cost?

Imagine saving $5.76 on API calls, then spending an extra 33 minutes checking the answers. Is that a good trade? At $10 per hour you save 26 cents. At $60 per hour you spend an extra $27.24.

[Open the calculator file](./answer-cost.html), choose **Download raw file**, then open the saved HTML in a browser. It works offline with JavaScript enabled. There is no sign-up, tracking or API call. You only need totals, so keep customer data and credentials out of the worksheet.

## Try it in one minute

1. Choose **Load example**. The same 100 cases pass review in both batches. These are fictional inputs.
2. Compare the **$0**, **$10** and **$60** review rates. Watch which batch costs less.
3. Enter **10.47** and then **10.48** in the hourly rate field. The cheaper batch switches between those two rates.

| Cost for 100 accepted answers | Batch A | Batch B |
| --- | ---: | ---: |
| API calls, including retries | $19.20 | $24.96 |
| Total review time | 45 min | 12 min |
| Total at $10/hour | $26.70 | $26.96 |
| Total at $60/hour | $64.20 | $36.96 |
| Per accepted answer at $60/hour | $0.6420 | $0.3696 |

![At 60 dollars per review hour, the faster batch costs 36.96 dollars in total.](./review-cost.png)

## Check the result

For each batch, add API fees to review minutes multiplied by the hourly rate divided by 60. Divide that sum by the number of accepted answers.

The two totals are equal when an extra 33 minutes of review costs $5.76. Divide 5.76 by 0.55 hours to get about $10.4727 per hour. This shortcut works here because both batches passed the same 100 cases.

At $10.48 per hour, both totals round to $27.06. Before rounding, A costs $27.060 and B costs $27.056. The calculator uses the full amounts to choose the lower cost.

Set the rate back to $60 and change B to **90 accepted answers**. Ten cases still need work. Count those cases separately and estimate the cost of finishing them before you choose a workflow. With zero accepted answers, a cost per accepted answer is undefined.

## Use your own numbers

- Pick the same cases and acceptance criteria for both workflows.
- Include every billed attempt and time spent checking or correcting drafts. Count each accepted case once.
- Keep every cost in USD. Review any differences in quality and turnaround time alongside the unit cost.

For a monthly budget, [estimate n8n executions and model calls](https://toolstacknotes.com/guides/n8n-ai-workflow-cost/?utm_source=github&utm_medium=organic&utm_campaign=accepted_answers&utm_content=batch_example). The guide opens on Tool Stack Notes. If your API bill already covers those calls, count them only once.

Tool Stack Notes used AI assistance to prepare this example and verified the calculations locally.
