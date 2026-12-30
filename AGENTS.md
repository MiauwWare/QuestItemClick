# QuestItemClick — project spec for AI assistants

World of Warcraft addon for **Forever** only (`## Interface: 16001`). Forever is Classic-era game rules on the **modern**
client, so it has the modern APIs. No external libraries; plain Lua + Blizzard API. Sister addons (same author, same
patterns): BagPlanner, BetterTransmog, SpellMuter, AudioSync. When in doubt, do it the way BagPlanner does.

Author / credit: **Miauwware**. "Made with love by Miauwware" must stay in the TOC (`## Author`, `## Notes`), `/qic help`
and the README. Repository: https://github.com/MiauwWare/QuestItemClick. CurseForge project id **1906262**
(`## X-Curse-Project-ID` in the TOC): a pushed version tag uploads there.

The name: QuestClick was the working title. QuestClicks (quest item bar) and QuestClickTarget already exist on CurseForge.

## What it does (user requirements — do not regress)

1. A quick **right-click on a quest mob uses the matching quest item** on it, like Retail does by itself.
2. Every other right-click stays the game's own: other mobs, players, corpses with loot, items on cooldown, and with
   Shift, Ctrl or Alt held. Holding or dragging still turns the camera.
3. Simple: no settings page, no minimap button, no window except What's new. Slash commands only.
4. As lightweight as possible: nothing runs until the right mouse button goes down.

## Why it exists

The game has this built in: the CVar `interactQuestItems` ("Enable Quest Item use as an interaction", default 1, on both
clients). It is assumed to do nothing for Forever's old quests because they lack the data; `/qic` prints "game match" per
item, which tells. The addon itself works in game (user, 2026-12-26); whether the game matches items by itself there is still unknown.

## How the item is found (`Items.lua`, `ns.FindItem(unit)`)

1. `C_QuestItemUse.CanUseQuestItemOnObject(itemLocation, unit)`: the game's own answer.
2. Else the unit's tooltip (`C_TooltipInfo.GetUnit`): `QuestTitle` lines carry the quest ID (`line.id`), `QuestObjective`
   lines `completed`; lines below another player's `QuestPlayer` line are skipped. The quest's item is
   `GetQuestLogSpecialItemInfo(logIndex)`. `C_Item.IsItemInRange` is nil when the item can't be used on the unit at all;
   false (too far) still counts, so the click says "Out of range" and doesn't start a fight.
3. Else, if such a quest has no known item: the only quest item in the bags that fits. Two or more: do nothing.
- "Invalid target" (`SPELL_FAILED_BAD_TARGETS`) right after a use: that item on that npc is not tried again until `/reload`.
- **The mob's GUID can be a secret value**, also out of combat (v1.0.0 threw an error in `CanLootUnit` on every such
  right-click; reported by the user 2026-12-30, where exactly is not known). `Compat.GetUnitGUID` returns nil then, and the
  click stays the game's own. Never call `UnitGUID` directly.
- Equippable items are never used (it would equip them).

## How the click works (`Click.lua`, read before touching)

- `GLOBAL_MOUSE_DOWN` fires early enough to rebind `BUTTON2` for the same click (BetterFishing and EllesmereUI's fishing do
  the same). `Arm` binds it to a `SecureActionButton` (`type=item`, `unit=mouseover`, acts on release).
- That replaces the game's own right-button handling, so `MouselookStart` / `MouselookStop` turn the camera once the button
  is held `HOLD_TIME` or moved `DRAG_DISTANCE`, and the use is cancelled.
- **Never in combat**: attributes and bindings are protected there. `PLAYER_REGEN_DISABLED` comes just before the lockdown
  and disarms. Every `SetAttribute` / binding call must stay behind `InCombatLockdown()`.
- The `watcher` OnUpdate runs only while a click is ours, and cleans up when the release never arrives (click on a UI frame,
  combat).

## Files

| File | Responsibility |
|---|---|
| `QuestItemClick.toc` | Metadata, SavedVariables, client, load order (Compat → Core → Items → Click → ChangelogData → Changelog). |
| `Compat.lua` | Client check, `GetUnitGUID` (nil when secret), `CreatePanelFrame`. |
| `Core.lua` | DB defaults, event bus (`ns.RegisterEvent`), `ns.Print`, slash commands, the `/qic` check. |
| `Items.lua` | `ns.FindItem`, `ns.Reject`, `ns.DescribeItems` (see above). |
| `Click.lua` | The secure button, arming, camera turning (see above). |
| `ChangelogData.lua` | **GENERATED** from `CHANGELOG.md` by `tools/make_changelog.py`. Never edit by hand. |
| `Changelog.lua` | What's new window: one line per change, details (and picture) on click, everything since the player's last version merged after an update; "All versions" is one flat list, newest first; the same file in all of Miauwware's addons except `COMMAND`; after an update it opens once, or one chat line if `showWhatsNew` is off (default on). |
| `README.md` | Short on purpose: what it is, how to start, links. Only changes for a big new feature. Not the place for details. |
| `docs/GUIDE.md` | How every feature and command works **now**. Update it when behavior changes. Not shipped. |
| `docs/CURSEFORGE.md` | The CurseForge page: name, summary, description, categories. Not shipped. |
| `tools/test_addon.py` | Runs Items.lua and Click.lua in a simulated client (Lua 5.1, `pip install lupa`). Run it after every change. |
| `tools/make_logo.py` | Logo generator (gold cat-eared quest mark, mouse with a lit right button, purple tile). Rerun after editing; never hand-edit outputs. |
| `media/logo.tga` | 64x64 in-game icon. Shipped. `art/` (CurseForge avatar) and `tools/` are not shipped. |

## Saved data

`QuestItemClickDB` (account-wide): `enabled`, `showWhatsNew`, `changelogWindow`, `lastSeenVersion`. New settings: add to
`ns.DEFAULTS` (Core.lua) and a slash command.

## Slash commands

`/qic` or `/questitemclick` → check the mob under the cursor · `on` / `off` · `changelog` · `whatsnew` · `help`.

## Releasing (CurseForge + GitHub)

**Follow [RELEASING.md](RELEASING.md)**. Pushing a release tag publishes to all players: never tag or push a
release, and never push to `main`, without the user's explicit go-ahead for that version. Beta tags (`vX.Y.Z-beta1`)
go to testers only (RELEASING.md > Beta versions for testers) and need the same go-ahead.

Changelog: `CHANGELOG.md` is the single source (CurseForge + in-game What's new via `ChangelogData.lua`),
same subset and rules as BagPlanner. New work goes under `## Unreleased`. Always run
`python tools/make_changelog.py` after editing it.

**Make it look as nice as it can (user requirement, for every note and every release):** every note under New has a fitting icon
in `tools/whats_new_icons.json`, not the same one as its neighbors (`make_changelog.py --check` fails without one). **Before a
release or a beta**, go through all its notes: wherever a player would like to see it, the note gets a picture (the script lists the
New notes without one). Bring the way the screenshots are made up to date first: what to show and how is written down in
RELEASING.md > Update the changelog. Look at every picture before it goes out.

Each note is one line in the window: `- **Name.** One short sentence.` Everything after that sentence, and nested
bullets, show when the player opens the line; end them with `Where: ...`. Pictures are optional:
`media/whats-new/<name-in-lower-case-with-dashes>.jpg`, 512x256 or 1024x512; icons for new features: `tools/whats_new_icons.json`.
The script adds the picture links below the notes in `CHANGELOG.md` itself; never write them by hand, and never move or
rename a released picture in `media/whats-new/` (CurseForge loads them from the main branch).

## Conventions

- Guard APIs that might not exist on this client. Language-server warnings on guarded fallbacks and on
  Blizzard globals are expected.
- Chat output via `ns.Print`. Only edit inside `QuestItemClick/` (the AddOns folder holds third-party addons).
- Testing is manual in game (`/reload`) before a release (RELEASING.md step 3).
