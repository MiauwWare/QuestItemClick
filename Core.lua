-- QuestItemClick: Core
-- Saved settings, event bus, chat output and slash commands. The feature itself is in Items.lua, Click.lua and
-- Cursor.lua.

local ADDON, ns = ...

ns.CREDIT = "Made with love by Miauwware"

ns.DEFAULTS = {
    enabled = true,
    cursorIcon = true,    -- show the item's icon at the cursor while a right-click would use it
    showWhatsNew = true,  -- open the What's new window once after an update (off: a chat line)
    changelogWindow = {}, -- What's new window: point, relPoint, x, y, tall (height, once resized)
    -- lastSeenVersion (no default): the addon version the player last logged in with
}

---------------------------------------------------------------------------
-- Utilities
---------------------------------------------------------------------------

function ns.Print(msg)
    DEFAULT_CHAT_FRAME:AddMessage("|cff33ff99QuestItemClick|r: " .. tostring(msg))
end

-- Event bus: several files can listen to the same event.
local eventFrame = CreateFrame("Frame")
local handlers = {}

function ns.RegisterEvent(event, fn)
    if not handlers[event] then
        handlers[event] = {}
        eventFrame:RegisterEvent(event)
    end
    table.insert(handlers[event], fn)
end

eventFrame:SetScript("OnEvent", function(_, event, ...)
    local list = handlers[event]
    if not list then return end
    for i = 1, #list do list[i](event, ...) end
end)

ns.RegisterEvent("ADDON_LOADED", function(_, name)
    if name ~= ADDON then return end
    ns.isNewInstall = QuestItemClickDB == nil
    QuestItemClickDB = QuestItemClickDB or {}
    local db = QuestItemClickDB
    ns.db = db
    for k, v in pairs(ns.DEFAULTS) do
        if db[k] == nil then db[k] = type(v) == "table" and CopyTable(v) or v end
    end
end)

---------------------------------------------------------------------------
-- Slash commands
---------------------------------------------------------------------------

local function OnOff(v) return v and "|cff00ff00on|r" or "|cffff4040off|r" end

local HELP = {
    "|cffffd100/qic|r while pointing at a mob: which quest item a right-click uses, and why",
    "|cffffd100/qic on|r or |cffffd100/qic off|r: turn the addon on or off",
    "|cffffd100/qic icon|r: show the item's icon at the cursor, on or off",
    "|cffffd100/qic changelog|r: what's new",
    "|cffffd100/qic whatsnew|r: open What's new after an update, on or off",
    "|cffffd100/qic kofi|r: buy me a coffee on Ko-fi",
    "Shift, Ctrl or Alt + right-click is always a normal right-click.",
}

-- What would a right-click do on the mob under the cursor (or the target)?
local function Check()
    local unit = UnitExists("mouseover") and "mouseover" or UnitExists("target") and "target"
    if not unit or UnitIsPlayer(unit) then
        ns.Print("Point at a mob (or target it) and type /qic again. More: /qic help")
        return
    end
    if InCombatLockdown() then
        ns.Print("Only works out of combat.")
        return
    end
    if not ns.Compat.GetUnitGUID(unit) then
        ns.Print("Normal right-click: the game hides this mob from addons here.")
        return
    end
    if not ns.db.enabled then ns.Print("The addon is " .. OnOff(false) .. ". Turn it on with /qic on.") end

    local item, why = ns.FindItem(unit)
    local name = UnitName(unit) or "?"
    if item then
        ns.Print(("%s: right-click uses %s (%s)."):format(name, ns.ItemName(item), why))
    else
        ns.Print(("%s: normal right-click (%s)."):format(name, why))
    end
    for _, line in ipairs(ns.DescribeItems(unit)) do ns.Print(line) end
    ns.Print("- the game's own setting (interactQuestItems): " .. tostring(C_CVar.GetCVar("interactQuestItems")))
end

function ns.RunCommand(msg)
    local db = ns.db
    local cmd = (msg or ""):lower():match("^%s*(%S*)")
    if cmd == "" then
        Check()
    elseif cmd == "on" or cmd == "off" then
        db.enabled = cmd == "on"
        ns.Print("Right-click to use quest items " .. OnOff(db.enabled) .. ".")
    elseif cmd == "icon" then
        db.cursorIcon = not db.cursorIcon
        ns.Print("Show the item's icon at the cursor " .. OnOff(db.cursorIcon) .. ".")
    elseif cmd == "changelog" then
        ns.ToggleChangelog()
    elseif cmd == "whatsnew" then
        db.showWhatsNew = not db.showWhatsNew
        ns.Print("Open What's new after an update " .. OnOff(db.showWhatsNew) .. ".")
    elseif cmd == "kofi" or cmd == "ko-fi" then
        ns.ShowSupport()
    else
        for _, line in ipairs(HELP) do ns.Print(line) end
        ns.Print(("Client: %s (%d). %s"):format(ns.Compat.flavor, ns.Compat.interface, ns.CREDIT))
    end
end

SLASH_QUESTITEMCLICK1 = "/qic"
SLASH_QUESTITEMCLICK2 = "/questitemclick"
SlashCmdList.QUESTITEMCLICK = ns.RunCommand
