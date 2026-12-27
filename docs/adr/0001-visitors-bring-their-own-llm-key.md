# Visitors bring their own LLM key

The app needs an LLM to write answers, and the owner does not want to pay for other people's usage of a personal project. Each visitor therefore supplies their own provider key, and the owner's key is never used to answer a visitor.

## Considered Options

- **Owner's key with a daily cap**: visitors could try it at once, but the owner pays for strangers.
- **Self-hosted model**: no per-question cost, but the owner's 6 GB GPU only fits small models and the machine would have to stay on.

## Consequences

- Most people who open a portfolio link have no key, so the app has to show something useful without one.
- Visitors choose the model, so answer quality is no longer fixed by us. We need a minimum standard for which models are allowed.
- Search cannot depend on a visitor's key.
