# Shael 0.1.0 Alpha

Minecraft 1.20.1 with Forge 47.4.28. Private playtest build for CurseForge.
The manifest version stays numeric. The alpha designation belongs to the release notes.

## Development

Keep the working tree in the playable profile. Git stores the manifest and selected overrides.
The builder uses Git to select tracked and new non-ignored files under config,
defaultconfigs, kubejs, scripts and datapacks. Run in this repository with Git available.
Review git status --short -uall before release. Keep caches, IDs and personal settings
out of Git via .gitignore. The CurseForge app exporter does not read .gitignore.
Use the built ZIP for the clean profile. The builder checks common private-data patterns
and ATM9 identifiers. Review new files manually as well, especially new server settings.
Before adding any mod, check its world generation against the existing ore policy.
Update the version in manifest.json for each subsequent release.

Run `python tools/build.py` from this profile to create the ZIP under releases.
After reviewing mod changes, use `python tools/build.py --refresh` to update the pinned
CurseForge project and file IDs. Review the manifest diff. The builder checks file sizes and
local metadata. It cannot verify remote availability or detect every same-size change.
Keep the original ZIP for each distributed version. Rebuilding the same version replaces it.

## Testing and sharing

Import the ZIP into a separate CurseForge profile. To share the candidate by code,
generate a code from that clean profile with mods, config and kubejs selected.
Avoid exporting settings, worlds or caches from a played profile. Import the code on
another installation to confirm the expected files transferred. Codes expire after seven days.

Check the KubeJS log on first load and after a reload. Check JEI for pressing, rolling,
raw block smelting, nugget packing and XP conversion. Test all four XP selectors with
both machines. Check vanilla and oak chests, storage parts, construction wands and
Structurize tools in a standard crafting table. Verify lead and zinc in new chunks.
Use only a backup copy for migration tests. Block Swap retro-generation also affects
matching player-placed blocks. Do not assume a downgrade will restore them.

## ATM9 comparison

The original comparison found 12 matching scripts carrying explicit restrictions.
Removed conflicts.js, xpFluids.js and the ten postUnify scripts from the live server scripts.
Shael uses two new scripts for tagged metalworking, Blue Skies tags, XP conversion and sticks.
Use Polymorph for competing choices instead of hiding storage tiers or replacing tool recipes.
Keep native alloy recipes and skip absent mods. The prior conflict script threw errors in
the development log. Recipe parity with ATM9 is not the goal.

The unification material list was built from Forge item tag paths in installed JARs and
vanilla and Blue Skies metals. Provider order retains the requested priorities.
## Gameplay settings in the 0.1.0 playtest build

The release includes a reviewed snapshot of the tested world's 56 Forge server TOMLs
and three FTB settings files in defaultconfigs. JEI's existing default matches the
world's server INI. JourneyMap starts with an empty explicit admin list. These are
defaults for new worlds. Existing saves and multiplayer hosts retain their own settings.
Don't copy an entire save into the distribution. Review server settings again after edits.

The KubeJS common settings are included. The builder packages tools/DraconicEvolution.cfg
in config/brandon3055 in place of the live file. Refresh this snapshot if you change
gameplay settings, keeping serverID and the Client section out of it. Player preferences,
hardware settings, world data, histories and private identifiers stay local.
