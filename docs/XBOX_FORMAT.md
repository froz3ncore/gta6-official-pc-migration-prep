# Xbox Save Format Observations

These observations are from a limited set of Xbox Series story saves on build `1.0.2.1`. Treat field layouts as build-specific until verified on additional samples.

## Container

- The inspected story slots used ASAV v2. Keep the associated `Save Game Data` and `Save Game Header` together.
- The story payload inspected through external tools was JSAV v3. Two parsers produced matching results for the sample set.

| ASAV story header offset | Observed field |
|---|---|
| `0x20` | Unix timestamp in seconds. |
| `0x150` | Autosave marker. The observed automatic slot used `0x10000` and the manual slot used `0`. |
| `0x154` | Accumulated playtime in milliseconds. |
| `0x158` | Floating-point `TotalProgressMade` without a subclass. |
| `0x15C` | Slot number. |
| `0x168` | Logical file end, including the integrity tag. |

The inspected JSAV payloads contained 82 chunks. Observed chunk IDs include player statistics (`0x0635CBD9`), inventory (`0xD3F59A5E`), and the completion list (`0x5299E475`).

## Format comparison

For each new Xbox or official PC build, record the container and payload versions, the outer layout, the chunk IDs and the fields used to compare story state. Validate manual and automatic slots independently. Similar filenames or chunk IDs are useful observations and still require format and in-game validation.

[External tools](TOOLS.md) · [Official PC sample checklist](OFFICIAL_PC_CHECKLIST.md)
