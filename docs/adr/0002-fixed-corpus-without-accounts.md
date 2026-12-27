# Fixed corpus, no accounts, no visitor uploads

Anyone can ask questions, but only the owner adds documents. Scores from the eval gate are only comparable while the corpus stays the same, and the gate is the point of this project.

## Considered Options

- **Visitor uploads**: a livelier demo, but the golden dataset says nothing about files we have never seen, and we would have to handle malicious files and personal data.
- **Accounts with private documents**: every search would need an owner filter, and one missed filter leaks someone's document. It would also mean login, account deletion and PDPA duties.

## Consequences

Adding accounts later means changing the database schema and every search query.
