# Research Questions

The project covers official PC migration. Existing Xbox exporters and save inspectors provide the source evidence for that work. [External tools](TOOLS.md)

Before choosing a conversion strategy, a native PC sample set should answer:

- Does the official PC release use the same container and payload versions as Xbox on the tested builds?
- Which files represent story slots, player profile and settings on each platform?
- Which story state fields are shared, and which depend on the target platform, build or player account?
- Can a generated PC save load and survive a subsequent autosave and reload?

Record observations with the source platform, export tool version and game build. Use [the sample checklist](OFFICIAL_PC_CHECKLIST.md) to make comparisons reproducible.
