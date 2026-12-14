# Module spec

One page per module, at `docs/specs/<module>.md`. Plain words.

```markdown
# <module name>

**Purpose:** one sentence: what it does and for whom.

## Inputs
| Name | Type / schema | Grain (one row per) | Source |

## Outputs
| Name | Type / schema | Grain | Consumer |

## Rules that must hold
- Invariants (no null keys, sorted by time, ids unique, units, timezone).

## When it fails
- What it raises or returns on bad input; what it never does silently.

## Owner and change notes
- Who to ask; what else breaks when this changes.
```

Keep it under a page. Link to code with `path:line`; run `/docs drift` to catch rot.
