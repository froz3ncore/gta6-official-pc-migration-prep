# Official PC Sample Checklist

Use native saves produced by the official PC game. For an initial matched comparison, use the same player account where practical and work with copies of each export.

## Capture

- [ ] Record the storefront, game build, operating system, export tool version, and UTC capture time.
- [ ] Export a manual story save and an autosave, with the accompanying data and headers.
- [ ] Capture the player profile and settings containers if they are available.
- [ ] Keep the original directory layout and record any files omitted by the export.
- [ ] Inventory and verify the PC snapshot and record the exact Xbox snapshot used for comparison.

## Compare

- [ ] Map PC files to their Xbox counterparts and identify the outer container layout.
- [ ] Compare container versions, header fields, length and integrity metadata.
- [ ] Identify account, device, platform, or build dependencies relevant to normal loading.
- [ ] Compare payload versions, chunk identifiers, ordering, and schemas.
- [ ] Record observations separately for story slots, profile, and settings.

## Validate a migration

- [ ] Confirm that a native PC save can be inspected independently.
- [ ] Identify which source fields can be preserved and which target fields the game generates.
- [ ] Verify the generated copy against the expected PC format and source story state.
- [ ] Load the copy into the official PC game and check story progress, inventory and balances against the actual source sample.
- [ ] Continue playing, generate a fresh autosave, and reload it to confirm the round trip.

Pin the test to the sample's slot, build, capture time, and SHA-256. Keep the samples and player-specific expected values in local test records.
