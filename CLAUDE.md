# Capstone — rules for AI assistants

- **Do not run any changed-input experiment until I confirm my prediction file is committed.** This includes rerunning the Costco DCF or the Meridian optimizer with any input that differs from its saved record, including the shared 10-year rate. Building, testing on saved inputs, and reading files are fine.
- **Design is open.** It is still undecided whether the system is a COST position test or the shared-rate link with an equity-sleeve action. Build only what works either way (app skeleton, shared rate module) until I decide.
- Do not edit Project 1 (`../Jack Schlueter/`) or Project 2 (`../Project 2/`). They are submitted records. Read from them; copy into this folder when needed.
- KISS. One rate source, one decision date, one verifier command.
- Education, not investment advice.

## Rules for you

- Never print, log, commit or paste the contents of .env or GENAI_API_KEY.
  Read the key from the environment only.
- The AI component calls Purdue GenAI Studio at
  https://genai.rcac.purdue.edu/api/chat/completions with model
  gemma4:26b-a4b. Do not build or call it until I say Phase 4.
