# chipforge skills

These are agent skills in the superpowers format (obra/superpowers): a
`SKILL.md` file per skill with `name` and `description` frontmatter. A
coding agent reads the matching skill before it acts.

The skills are tailored to the chipforge workflow:

| Skill | When it runs |
|-------|--------------|
| `chip-design-brainstorm` | Before any new design or change |
| `rtl-test-first` | Before writing RTL or golden-model code |
| `systematic-chip-debug` | When a check fails or a design is infeasible |
| `ppa-autoresearch` | To run or extend the improvement loop |
| `chip-design-review` | Before reporting a design as done |

To use them with a coding agent, point the agent at this folder, or copy
the skills into your agent's skills directory.
