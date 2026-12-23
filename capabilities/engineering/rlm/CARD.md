# engineering/rlm — Very long input

Work through text far larger than the context window — code searches and counts, a sub-model reads the pieces, coverage is proved.

- **Use when:** recursive language model, rlm, long context, context window
- **Activation:** on-demand · priority 50 · context L2
- **Needs:** runtime none; codebase analysis first
- **Loads:** Agylite guide (skill agylite/engineering-rlm)
- **Done means:** pieces read plus filtered plus failed equals the total · every quote is found in the source by code
- **Related:** engineering/ai-systems, engineering/rag · **Fallback:** —
