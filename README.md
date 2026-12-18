# Grounded Checker

This project compares each answer sentence with the best-matching reference sentence using token overlap. It labels claims as supported, partial, unsupported, or contradicted.

## Run

```bash
python checker.py --reference "..." --answer "..."
python -m unittest -v
```

## Verdicts

- **Supported:** score is 0.8 or higher.
- **Partial:** score is 0.4 or higher but below 0.8.
- **Unsupported:** score is below 0.4.
- **Contradicted:** with at least 0.5 overlap, a changed number or negation conflicts with the best-matching reference sentence.

## Where it gets things wrong

The checker uses word overlap, so it lacks synonym understanding and can miss equivalent wording. For example, reference `Refunds are issued within 5 business days.` and answer `You get your money back in 5 days.` scored 0.29 and was marked unsupported because `money back` and `refund` share no words. Compound claims can also be misjudged when one sentence combines several facts.

With more time I would add a synonym list or use an entailment model.


