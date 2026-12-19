# Evaluate Design Walkthrough

The cases cover a written assessment, a resumed walkthrough after a governing requirement
changed, and removal of an unneeded mechanism. Each grader checks the decision and how the
answer follows from the supplied evidence.

From the checkout, use an authenticated Claude Code account and set the approved run budget.
Each case needs at least two passes in three completed sessions.

```sh
claude plugin eval . --ablation none --runs 3 --threshold 0.6666666666666666 \
  --no-publish --max-cost-usd "$budget" --output-dir "$report_dir"
```

Review individual responses against the criteria. If a response carries old coverage forward,
check that the sources support it. These cases use supplied scenario facts and do not exercise
the review-log writer or synchronization resolver. The offline tests exercise those tools.
