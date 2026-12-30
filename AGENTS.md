# QuestItemClick — project spec for AI assistants

World of Warcraft addon for **WoW Forever** only: Retail does this by itself.

What holds for all of Miauwware's addons (code rules, text, testing, which skill to use) is in the `AGENTS.md` of the
AddOns folder. This file has only what is specific to QuestItemClick.

Repository: https://github.com/MiauwWare/QuestItemClick. CurseForge project **1906262**.

**Never tag or push a release, and never push to `main`, without the user's explicit go-ahead for that version** (a beta
too). The steps are in the `wow-addon-release` skill, what is special here in [RELEASING.md](RELEASING.md).

The name: QuestClick was the working title. QuestClicks (quest item bar) and QuestClickTarget already exist on CurseForge.

## What it does (user requirements — do not regress)

1. A quick **right-click on a quest mob uses the matching quest item** on it, like Retail does by itself.
2. Every other right-click stays the game's own: other mobs, players, corpses with loot, items on cooldown, and with
   Shift, Ctrl or Alt held. Holding or dragging still turns the camera.
3. Simple: no settings page, no minimap button, no window except What's new. Slash commands only.
4. The item's **icon shows at the cursor** while pointing at a mob a right-click would use it on, and only then
   (`/qic icon`, default on).
5. As lightweight as possible: nothing runs until the mouse is over a mob or the right button goes down, and per-frame work
   stops as soon as the mob turns out not to matter.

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

## How the icon works (`Cursor.lua`)

- `SetCursor` has no effect while the mouse is over the game world, so the real cursor can't change: a small frame follows it.
- `ns.KeepsNormalClick` and `ns.FindMouseoverItem` (Click.lua) decide for both the click and the icon. Keep it that way: the
  icon must never show when the click would be a normal one.
- `UPDATE_MOUSEOVER_UNIT` starts it. It doesn't fire when the mouse leaves the mob, and holding a mouse button drops the
  mouseover for a moment, so an OnUpdate watches for both. It looks up the item 5 times a second at most.

## Files

| File | Responsibility |
|---|---|
| `QuestItemClick.toc` | Metadata, SavedVariables, client, load order (Compat → Core → Items → Click → Cursor → ChangelogData → Changelog). |
| `Compat.lua` | Client check, `GetUnitGUID` (nil when secret), `CreatePanelFrame`. |
| `Core.lua` | DB defaults, event bus (`ns.RegisterEvent`), `ns.Print`, slash commands, the `/qic` check. |
| `Items.lua` | `ns.FindItem`, `ns.Reject`, `ns.DescribeItems` (see above). |
| `Click.lua` | The secure button, arming, camera turning (see above). |
| `Cursor.lua` | The item's icon at the cursor (see above). |
| `tools/test_addon.py` | Runs Items.lua, Click.lua and Cursor.lua in a simulated client (Lua 5.1, `pip install lupa`). Run it after every change. |

Logo (`tools/make_logo.py`): gold cat-eared quest mark, mouse with a lit right button.

## Saved data

`QuestItemClickDB` (account-wide): `enabled`, `cursorIcon`, `showWhatsNew`, `changelogWindow`, `lastSeenVersion`.

## Slash commands

`/qic` or `/questitemclick` → check the mob under the cursor · `on` / `off` · `icon` · `changelog` · `whatsnew` · `kofi` · `help`.
