# Design System

The public repo should feel like a careful academic workspace, not a marketing
page.

## README

- Use Markdown, tables, Mermaid, badges, and compact examples first.
- Keep claims specific and testable.
- Avoid flashy visuals unless they explain the workflow.
- Use one strong diagram instead of many decorative images.

## HyperFrames

Use HyperFrames when the repo needs:

- an animated workflow preview
- a short video showing search -> validate -> write
- a visual release asset for GitHub social cards

Do not make HyperFrames a runtime dependency for the skills.

## Cult UI

Use Cult UI only if a docs site is added later with React/Next.js, Tailwind,
and shadcn/ui. Good candidates:

- `browser-window` for platform workflow demos
- `prompt-library` for reusable thesis prompts
- `code-block` for command examples
- `direction-aware-tabs` for platform-specific docs

Do not add a React app until the README and skills need it.

