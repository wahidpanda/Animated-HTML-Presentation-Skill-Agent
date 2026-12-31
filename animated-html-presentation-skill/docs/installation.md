# Installation and troubleshooting

## Claude
Skills are listed for Free and paid plans in Anthropic's help center (checked 2026-12-30); menu names
change, and some Anthropic pages differ about uploads on Free. Current steps:
https://claude.com/docs/skills/how-to and https://support.claude.com/en/articles/12512180-use-skills-in-claude
Turn on code execution, then add the ZIP. The ZIP has the folder `animated-html-presentation/` at its top.
Organisation accounts may need an admin to allow uploads.

## Other agents
Copy the skill folder into the agent's documented skills directory. Many read `.agents/skills/`;
check your agent's docs. Only Claude's format was checked against official docs, and no other agent
was run during testing.

## Troubleshooting
| Problem | Fix |
|---|---|
| Skill not used | Enable it; mention "presentation" or name the skill |
| Studio says no JSON | Paste the whole answer, including `{ }` |
| Speaker view does not open | Allow pop-ups, or press N |
| PDF has no colours | Enable background graphics |
| Bangla looks different | Install Noto Sans Bengali or embed it |
