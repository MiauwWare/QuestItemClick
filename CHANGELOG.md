# QuestItemClick

## Unreleased

### New

- **See the item at your cursor.** Point at a quest mob and the quest item's icon shows next to the cursor.
  - It only shows when a right-click would use the item, so not in combat, on cooldown, or with Shift, Ctrl or Alt held.
  - Where: on by default, `/qic icon` turns it off or on.

## v1.0.1 (2026-12-30)

### Fixed

- **No more errors on right-click.** Where the game hides mobs from addons, you now get a normal right-click.
  - The quest item isn't used there. `/qic` tells you when that is the case.

## v1.0.0 (2026-12-26)

**First version.** Right-click a quest mob to use your quest item on it, on WoW Forever.

### New

- **Right-click a quest mob to use your quest item.** No macro, no targeting and no item bar needed.
  - Point at the mob and right-click: the item is used on it.
  - Works out of combat. The game doesn't let addons change what a click does during a fight.
- **The right item by itself.** The addon looks up which quest needs the mob, and uses that quest's item.
  - Other mobs, players, corpses with loot and items on cooldown get a normal right-click.
  - If the game answers "Invalid target", that mob gets normal clicks again.
- **The camera still turns.** Hold or drag the right mouse button on a quest mob to look around, as always.
- **Attack or talk instead.** Hold Shift, Ctrl or Alt for a normal right-click.
- **See what a click will do.** Type `/qic` while pointing at a mob.
  - It shows which item a right-click uses, and why.
  - `/qic off` turns the addon off, `/qic help` lists every command.
