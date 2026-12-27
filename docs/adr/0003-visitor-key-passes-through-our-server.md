# The visitor key passes through our server

The browser sends the visitor key to our server with each question, and the server calls the LLM provider. The server uses the key for that one request and never stores or logs it. We chose this so the eval gate tests the same code that answers visitors.

## Considered Options

- **Browser calls the provider directly**: the key would never reach us, but the gate would test Python code while visitors run separate browser code. The server also could not check citations before showing them, or measure answer time and token use for Grafana.

## Consequences

We are responsible for not leaking other people's keys. Tests must prove the key never reaches the logs, the database or the metrics. The key travels in the `Authorization` header because Caddy hides that one in its access log and would write a header we named ourselves in full, so the test has to go through Caddy too.
