# CurseForge page

What to fill in at https://authors.curseforge.com/#/projects/create/choose-game (World of Warcraft). Keep this file
the same as the page.

| Field | Value |
|---|---|
| Name | QuestItemClick - Right-Click Mobs to Use Quest Items |
| Summary | Right-click a quest mob and your quest item is used on it. No macros, no targeting, no item bar. For WoW Forever. |
| Logo | `art/logo-400.png` |
| Class | Addons |
| Main category | Quests & Leveling |
| License | All Rights Reserved |
| Source | https://github.com/MiauwWare/QuestItemClick |
| Issues | https://github.com/MiauwWare/QuestItemClick/issues |
| Dependencies | none |

No game name or version in the name: CurseForge rejects those. Forever comes from the file's game version.

## Description

# Use quest items by right-clicking the mob

Some quests give you an item to use on a mob or NPC. Normally you target it, open your bags and find the item, or write a
macro for every quest. With QuestItemClick you just **right-click the mob**, and the right quest item is used on it.

## What it does

- **One right-click** uses the quest item on the mob under your cursor. You don't have to target it first.
- **Finds the right item by itself**, also when you carry several quest items.
- **Nothing to set up.** No macros, no keybinds, no extra bar on your screen.
- **Your other clicks stay the same.** Other mobs, players, corpses with loot and items on cooldown get a normal right-click.
- **The camera still turns** when you hold or drag the right mouse button.
- **Want to attack or talk instead?** Hold Shift, Ctrl or Alt while you right-click.
- **Very light.** It does nothing until you press the right mouse button.

## Good to know

- It works **out of combat**. The game doesn't let addons change what a click does during a fight, so if you have to weaken
  a mob first, use the item from your bags.
- It works on **mobs and NPCs**, not on objects on the ground.
- Point at a mob and type `/qic` to see which item a right-click will use, and why.

## Commands

- `/qic`: check the mob under your cursor
- `/qic on` and `/qic off`: turn the addon on or off
- `/qic changelog`: what's new
- `/qic help`: every command

## Bugs and ideas

Did it pick the wrong item, or none? Please [let me know on GitHub](https://github.com/MiauwWare/QuestItemClick/issues),
with the name of the quest and what `/qic` says.

Made with love by Miauwware.
