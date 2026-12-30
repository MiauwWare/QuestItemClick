-- QuestItemClick: Items
-- Which quest item in the bags belongs to a mob. Runs only while pointing at a mob (Cursor.lua), on a
-- right-click on one, or for /qic.
-- See AGENTS.md > How the item is found.

local _, ns = ...

local LINE = Enum.TooltipDataLineType
local CanUseOn = C_QuestItemUse and C_QuestItemUse.CanUseQuestItemOnObject

-- ["npcID:itemID"] = true: the game said "Invalid target", so that mob gets normal clicks until the next /reload.
local rejected = {}

---------------------------------------------------------------------------
-- Which item belongs to this unit?
---------------------------------------------------------------------------

-- questID -> itemID, for the quests in the log that have a usable item; and the set of those items.
local function GetSpecialItems()
    local byQuest, isSpecial = {}, {}
    for index = 1, C_QuestLog.GetNumQuestLogEntries() do
        local info = C_QuestLog.GetInfo(index)
        if info and not info.isHeader then
            local link, _, _, showWhenComplete = GetQuestLogSpecialItemInfo(index)
            local itemID = link and C_Item.GetItemInfoInstant(link)
            if itemID then
                isSpecial[itemID] = true
                if showWhenComplete or not C_QuestLog.IsComplete(info.questID) then
                    byQuest[info.questID] = itemID
                end
            end
        end
    end
    return byQuest, isSpecial
end

-- The usable quest items in the bags: { id, bag, slot }.
local function GetBagItems(isSpecial)
    local items, seen = {}, {}
    for bag = 0, NUM_BAG_SLOTS do
        for slot = 1, C_Container.GetContainerNumSlots(bag) do
            local itemID = C_Container.GetContainerItemID(bag, slot)
            if itemID and not seen[itemID] then
                local classID = select(6, C_Item.GetItemInfoInstant(itemID))
                if (isSpecial[itemID] or classID == Enum.ItemClass.Questitem)
                    and C_Item.GetItemSpell(itemID)
                    and not C_Item.IsEquippableItem(itemID) then -- "using" those would equip them
                    seen[itemID] = true
                    items[#items + 1] = { id = itemID, bag = bag, slot = slot }
                end
            end
        end
    end
    return items
end

-- questID -> true for each quest that still needs something from this unit, read from its tooltip.
local function GetUnitQuests(unit)
    local quests = {}
    local data = C_TooltipInfo.GetUnit(unit)
    local questID
    local mine = true -- in a group the tooltip also lists the other players' progress
    for _, line in ipairs(data and data.lines or {}) do
        if line.type == LINE.QuestTitle then
            questID, mine = line.id, true
        elseif line.type == LINE.QuestPlayer then
            mine = line.leftText == UnitName("player")
        elseif line.type == LINE.QuestObjective and questID and mine and not line.completed then
            quests[questID] = true
        end
    end
    return quests
end

local function GetNpcID(unit)
    local guid = ns.Compat.GetUnitGUID(unit)
    return guid and select(6, strsplit("-", guid)) or "?"
end

local function OnCooldown(item)
    local start, duration = C_Container.GetContainerItemCooldown(item.bag, item.slot)
    return start and start > 0 and duration > 1.5 -- shorter is only the global cooldown
end

-- Returns the item to use on the unit and why, or nil, why not, and true if it only has to come off cooldown.
function ns.FindItem(unit)
    local byQuest, isSpecial = GetSpecialItems()
    local items = GetBagItems(isSpecial)
    if #items == 0 then return nil, "no usable quest items in your bags" end

    local npcID = GetNpcID(unit)
    local why = "none of your quest items match this mob"
    local waiting = false

    local function Usable(item)
        if rejected[npcID .. ":" .. item.id] then
            why = "the game refused the item on this mob earlier"
            return false
        elseif OnCooldown(item) then
            why, waiting = "the item is on cooldown", true
            return false
        end
        return true
    end

    -- 1. The game itself knows which item goes with which mob, for quests that have the data for it.
    if CanUseOn then
        for _, item in ipairs(items) do
            if CanUseOn(ItemLocation:CreateFromBagAndSlot(item.bag, item.slot), unit) and Usable(item) then
                return item, "the game says it can be used here"
            end
        end
    end

    -- 2. Otherwise: the mob is needed for a quest, and that quest's item can target it.
    -- IsItemInRange is nil when the item can't be used on the unit at all; too far away still counts, so the click
    -- gives "Out of range" and doesn't start a fight.
    local quests = GetUnitQuests(unit)
    if not next(quests) then return nil, why, waiting end
    local function CanTarget(item)
        return C_Item.IsItemInRange(item.id, unit) ~= nil
    end

    local questWithoutItem = false
    for questID in pairs(quests) do
        local itemID = byQuest[questID]
        if not itemID then questWithoutItem = true end
        for _, item in ipairs(items) do
            if item.id == itemID and CanTarget(item) and Usable(item) then
                return item, "it's the item of a quest that needs this mob"
            end
        end
    end

    -- 3. The game doesn't say which item the quest uses: only act if there is exactly one it could be.
    if questWithoutItem then
        local only
        for _, item in ipairs(items) do
            if not isSpecial[item.id] and CanTarget(item) then
                if only then return nil, "more than one quest item could fit this mob" end
                only = item
            end
        end
        if only and Usable(only) then
            return only, "it's the only quest item that fits this quest mob"
        end
    end
    return nil, why, waiting
end

-- The name under which Reject remembers this item on this mob.
function ns.GetRejectKey(unit, item) return GetNpcID(unit) .. ":" .. item.id end

function ns.Reject(key) rejected[key] = true end

-- For /qic: every quest and item that was looked at, as chat lines.
function ns.DescribeItems(unit)
    local lines = {}
    local byQuest, isSpecial = GetSpecialItems()
    for questID in pairs(GetUnitQuests(unit)) do
        lines[#lines + 1] = ("- needed for quest %d, quest item: %s"):format(questID, tostring(byQuest[questID] or "unknown"))
    end
    for _, item in ipairs(GetBagItems(isSpecial)) do
        local game = CanUseOn and CanUseOn(ItemLocation:CreateFromBagAndSlot(item.bag, item.slot), unit)
        lines[#lines + 1] = ("- %s: game match %s, in range %s"):format(ns.ItemName(item), tostring(game),
            tostring(C_Item.IsItemInRange(item.id, unit)))
    end
    return lines
end

function ns.ItemName(item) return C_Item.GetItemNameByID(item.id) or ("item " .. item.id) end
