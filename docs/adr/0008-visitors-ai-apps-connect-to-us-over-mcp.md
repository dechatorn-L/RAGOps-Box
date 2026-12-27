# Visitors' AI apps connect to us over MCP

Many visitors pay for an AI subscription but have no API key. We offer our search as an MCP server, so their own app (Claude, Codex) calls us and writes the answer on their plan. Nobody pays for API calls, and no login or key reaches us. It sits next to the visitor key from [ADR 0001](0001-visitors-bring-their-own-llm-key.md) and does not replace it.

## Considered Options

- **Our site calls the CLI on the visitor's machine**: this needs a helper program that every visitor must install, and a hole in it could let another site run commands on their computer. Google forbids third-party software from using the service behind Gemini CLI, and Anthropic does not permit developers to route requests through a user's plan on their behalf.
- **MCP only, no visitor key**: less to build, but the answer would be written where we cannot see it, so the eval gate could never measure answers.

## Consequences

- We cannot check citations before the visitor sees them. The tool returns the page with every passage and tells the app to cite it.
- Requests from Claude come from Anthropic's servers, not from the visitor's machine, so a limit per IP address would treat all Claude users as one person.
