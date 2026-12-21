# turnstile-spin (skill)

End-to-end setup skill for Cloudflare Turnstile. Loads when an agent is asked to add Turnstile, set up CAPTCHA, or protect a form from bots.

`SKILL.md` contains the OpenCode workflow. Product requirements come from the [Turnstile documentation](https://developers.cloudflare.com/turnstile/index.md).

## Layout

| File                              | Purpose                                                                |
| --------------------------------- | ---------------------------------------------------------------------- |
| `SKILL.md`                        | Main wizard instructions for the agent                                 |
| `scripts/auth-probe.sh`           | Probes the customer's Cloudflare API token for Turnstile scope         |
| `scripts/widget-create.sh`        | Creates the Turnstile widget via the Cloudflare API                    |
| `scripts/validate.sh`             | Dummy-siteverify + hostname check at the end of the wizard             |
| `scripts/persist-skill.sh`        | Installs the canonical skill bundle into the user's repo               |
| `references/vanilla-html.md`      | Code snippet for static / vanilla HTML projects                        |
| `references/nextjs-app.md`        | Code snippet for Next.js App Router projects                           |
| `references/nextjs-pages.md`      | Code snippet for Next.js Pages Router projects                         |
| `references/astro.md`             | Code snippet for Astro projects                                        |
| `references/sveltekit.md`         | Code snippet for SvelteKit projects                                    |
| `references/hugo.md`              | Code snippet for Hugo projects                                         |
| `references/skill-feedback.md`    | Steps for reporting problems with this skill to its maintainers        |
| `tests/validation.md`             | Validation cases matching the assertions in the PRD                    |

## How agents load it

In OpenCode, mention `@turnstile-spin` or load `turnstile-spin` with the `skill` tool. Use the returned base directory to find the bundled scripts and references. See [the workflow](./SKILL.md#conversation-flow) for the optional project copy.

## Related

- [Canonical docs page](https://developers.cloudflare.com/turnstile/spin/index.md)
- [`cloudflare/skills`](https://github.com/cloudflare/skills) — root index for all Cloudflare agent skills
- [Turnstile server-side validation](https://developers.cloudflare.com/turnstile/get-started/server-side-validation/index.md) — canonical siteverify reference
