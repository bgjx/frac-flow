# Design

The design documentation for FracFlow. Read the specification first, and use the
decision log to see why it differs from the original brief.

```{toctree}
:maxdepth: 1

specification
decisions
```

## Scientific design notes

Every non-trivial scientific feature starts with a design note in `docs/design/notes/`,
named `NNNN-short-title.md`. The note covers equations, assumptions, units, the
verification criteria and any decisions it proposes. The Computational Geophysicist
writes it, and the Software Engineer reviews it for implementability. When the first
note is added, list `notes/*` (glob) in the toctree above.
