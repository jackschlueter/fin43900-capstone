# Capstone — rules for AI assistants

- **Design (decided 2026-12-08):** the system is the shared-rate link. No COST position and no mandate test on Costco. Decision date 2026-10-16.
- **Baseline:** the 10-year yield of **5.09% (DGS10, 2026-10-16)**, read through `config.json`. It feeds Costco's WACC and Meridian's Signal stress only (Meridian's base case keeps the 4.30% training return). The baseline is not an experiment; its record is `records/baseline_2026-10-16/`.
- **Locked changed-input experiment:** the 10-year yield moves from **5.09% (2026-10-16) to 4.91% (2026-11-02)**, both read from the **2026-11-03 vintage** file. The decision date stays 2026-10-16 and every other input stays at its Oct 16 value; only `rate_observation_date` changes, with `experiment: "rate_2026-11-02"` in `config.json`. **Do not run it, or any other changed-input run, until I confirm my prediction file is committed.**
- Do not edit Project 1 (`../Jack Schlueter/`) or Project 2 (`../Project 2/`). They are submitted records. Read from them; copy into this folder when needed.
- KISS. One rate source, one decision date, one verifier command.
- Education, not investment advice.

## Rules for you

- Never print, log, commit or paste the contents of .env or GENAI_API_KEY.
  Read the key from the environment only.
- The AI component calls Purdue GenAI Studio at
  https://genai.rcac.purdue.edu/api/chat/completions with model
  gemma4:26b-a4b. Do not build or call it until I say Phase 4.
