# Releasing QuestItemClick

The steps are the same for all of Miauwware's addons: the `wow-addon-release` skill. This file has what is special about
QuestItemClick.

| | |
|---|---|
| Repository | https://github.com/MiauwWare/QuestItemClick |
| CurseForge project | 1906262 |
| Games | WoW Forever. Not Retail: the game does this by itself there |

## Test in the game

On top of the checks for every addon, which are in the skill. Use a quest with an item you use on a mob.

- [ ] `/qic` while pointing at the quest mob names the right item.
- [ ] A quick right-click on the mob uses the item on it, without targeting it first. Also on a second mob.
- [ ] Too far away: "Out of range", and no attack.
- [ ] Hold, and drag, the right button on the quest mob: the camera turns, no item is used, and the cursor comes back.
- [ ] Shift, Ctrl and Alt + right-click: a normal right-click.
- [ ] Other mobs, vendors, quest givers, players, corpses with loot, unit frames, empty ground: normal right-clicks.
- [ ] In combat, also when combat starts while the button is held: no "action blocked" message, camera not stuck.
- [ ] With several quest items in the bags: the right one for each mob.
- [ ] The item's icon shows next to the cursor on the quest mob, and goes away on other mobs, empty ground and unit frames,
      with Shift held, in combat, and when the objective is done. Also after turning the camera on the mob.
- [ ] Over the mob's nameplate: the icon shows only if a right-click there uses the item.
- [ ] `/qic icon` turns the icon off and on.
- [ ] `/qic off`: every right-click is normal; `/qic on`: it works again.

## Pictures

How each picture in the What's new window was made, so that the next one is quick:

| Picture | How it was made |
|---|---|
| `see-the-item-at-your-cursor` | **Still to take**: point at a mob for which you have the quest item, out of combat. In view: the mob, and the item's icon next to the cursor. It goes in `README.md` too, which leaves the icon out for now because v1.0.0 doesn't have it |
