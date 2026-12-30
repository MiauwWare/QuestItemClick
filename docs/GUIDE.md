# QuestItemClick guide

How everything works in the current version. For what changed when, see [What's new](../CHANGELOG.md).

- [Clicking](#clicking)
- [The icon at the cursor](#the-icon-at-the-cursor)
- [Which item it uses](#which-item-it-uses)
- [If it doesn't work](#if-it-doesnt-work)
- [Commands](#commands)

## Clicking

| You do | What happens |
|---|---|
| Quick right-click on a quest mob | The matching quest item is used on it. You don't have to target it. |
| Hold or drag the right button | The camera turns, as always. |
| Shift, Ctrl or Alt + right-click | A normal right-click: attack or talk. |
| Right-click anything else | Nothing changes: other mobs, players, corpses with loot, and items on cooldown. |

If the mob is too far away, you get "Out of range" and your character doesn't attack.

**Not in combat.** The game doesn't let addons change what a click does during a fight. If you have to weaken the mob
first, use the item from your bags, a macro or an item bar.

It is for mobs and NPCs, not for objects on the ground, and it doesn't change the interact key.

## The icon at the cursor

Point at a mob, and if a right-click would use a quest item on it, that item's icon shows next to the cursor. No icon
means a normal right-click: in combat, while the item is on cooldown, or with Shift, Ctrl or Alt held. It also shows when
the mob is still too far away.

`/qic icon` turns the icon off or on. The right-click works either way.

## Which item it uses

1. The item the game itself says belongs to that mob.
2. Otherwise, the item of the quest that still needs that mob.
3. If the game doesn't know the quest's item: the only quest item in your bags that fits. If more than one fits, you get a
   normal right-click.

If the game answers "Invalid target", that mob gets normal right-clicks until you log in again or type `/reload`.

## If it doesn't work

Point at the mob and type `/qic`. It shows which item a right-click uses, or why it uses none. If that looks wrong, please
[report it](https://github.com/MiauwWare/QuestItemClick/issues) with those lines.

In some places the game hides mobs from addons. There every right-click is a normal one, and `/qic` says so.

## Commands

| Command | What it does |
|---|---|
| `/qic` | While pointing at a mob: which item a right-click uses, and why |
| `/qic on`, `/qic off` | Turn the addon on or off |
| `/qic icon` | Show the item's icon at the cursor, on or off |
| `/qic changelog` | What's new |
| `/qic whatsnew` | Open What's new after an update, on or off |
| `/qic kofi` | Buy me a coffee: shows the link to my Ko-fi page |
| `/qic help` | Every command |
