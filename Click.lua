-- QuestItemClick: Click
-- Right-click a quest mob to use the matching quest item on it.
--
-- Nothing here runs until the right mouse button goes down. If the unit under the cursor has a matching quest item, that
-- one click is sent to a secure button that uses the item on "mouseover". The binding is set inside GLOBAL_MOUSE_DOWN,
-- which is early enough for the same click, and is removed when the button is released. The game only allows this out
-- of combat. See AGENTS.md for the rules this file must keep.

local _, ns = ...

local HOLD_TIME = 0.25     -- seconds: held longer than this, the click turns the camera instead
local DRAG_DISTANCE = 4    -- pixels: same, when the mouse moves this far
local RELEASE_GRACE = 0.1  -- seconds between the button going up and cleaning up a click that never arrived
local ERROR_WINDOW = 1.5   -- seconds after a use in which "Invalid target" is about our item

local button = CreateFrame("Button", "QuestItemClickButton", UIParent, "SecureActionButtonTemplate")
button:SetSize(1, 1)
button:SetPoint("CENTER")
button:SetAlpha(0)
button:EnableMouse(false)
button:RegisterForClicks("AnyDown", "AnyUp")
button:SetAttribute("unit", "mouseover")
button:SetAttribute("useOnKeyDown", false) -- act on release: by then we know it wasn't a camera turn

local watcher = CreateFrame("Frame") -- runs only while the click is ours
watcher:Hide()

local errors = CreateFrame("Frame") -- listens only right after a use

local armedGUID, armedKey      -- the unit the click started on, and its key for ns.Reject
local pressed, turning         -- the secure button got the press; the press became a camera turn
local pressTime, pressX, pressY, releasedAt

local function Disarm()
    armedGUID = nil
    if InCombatLockdown() then return end -- never armed in combat: PLAYER_REGEN_DISABLED comes before the lockdown
    ClearOverrideBindings(button)
    button:SetAttribute("type", nil)
end

local function StopTurning()
    if turning then
        turning = false
        MouselookStop()
    end
end

local function Finish()
    watcher:Hide()
    pressed = false
    StopTurning()
    Disarm()
end

-- True when a right-click is the game's own now, whatever is under the cursor.
function ns.KeepsNormalClick()
    return not ns.db.enabled or InCombatLockdown() or IsModifierKeyDown() or IsMouseButtonDown("LeftButton")
        or IsMouselooking() or SpellIsTargeting() or GetCursorInfo() ~= nil
end

-- The item a right-click uses on what is under the cursor, or nil and whether that is only because of a cooldown.
function ns.FindMouseoverItem()
    if not UnitExists("mouseover") or UnitIsPlayer("mouseover") then return nil end
    local guid = UnitGUID("mouseover")
    if not guid or (issecretvalue and issecretvalue(guid)) or (CanLootUnit and CanLootUnit(guid)) then return nil end
    local item, _, waiting = ns.FindItem("mouseover")
    return item, waiting
end

local function Arm()
    if armedGUID or ns.KeepsNormalClick() then return end
    local item = ns.FindMouseoverItem()
    if not item then return end

    armedGUID, armedKey = UnitGUID("mouseover"), ns.GetRejectKey("mouseover", item)
    pressed, turning, releasedAt = false, false, nil
    pressTime = GetTime()
    pressX, pressY = GetCursorPosition()
    button:SetAttribute("item", "item:" .. item.id)
    button:SetAttribute("type", "item")
    SetOverrideBindingClick(button, true, "BUTTON2", "QuestItemClickButton")
    watcher:Show()
end

button:SetScript("PreClick", function(self, _, down)
    if down then
        pressed = true
    elseif not InCombatLockdown() and self:GetAttribute("type") then
        if UnitGUID("mouseover") ~= armedGUID then
            self:SetAttribute("type", nil) -- the mob walked out from under the cursor
        else
            errors:RegisterEvent("UI_ERROR_MESSAGE")
            errors.key, errors.untilTime = armedKey, GetTime() + ERROR_WINDOW
        end
    end
end)

button:SetScript("PostClick", function(_, _, down)
    if not down then Finish() end
end)

-- Our click replaces the game's own right-button handling, so holding or dragging has to turn the camera here.
watcher:SetScript("OnUpdate", function()
    local now = GetTime()
    if not IsMouseButtonDown("RightButton") then
        -- Normally PostClick has already cleaned up. Not if the click went to a UI frame, or combat took the binding.
        releasedAt = releasedAt or now
        if now - releasedAt > RELEASE_GRACE then Finish() end
        return
    end
    if not pressed or turning then return end
    local x, y = GetCursorPosition()
    if now - pressTime > HOLD_TIME or math.abs(x - pressX) > DRAG_DISTANCE or math.abs(y - pressY) > DRAG_DISTANCE then
        turning = true
        if not InCombatLockdown() then button:SetAttribute("type", nil) end
        MouselookStart()
    end
end)

errors:SetScript("OnEvent", function(self, _, _, message)
    if GetTime() > self.untilTime then
        self:UnregisterAllEvents()
    elseif message == SPELL_FAILED_BAD_TARGETS then
        self:UnregisterAllEvents()
        ns.Reject(self.key)
    end
end)

ns.RegisterEvent("GLOBAL_MOUSE_DOWN", function(_, mouseButton)
    if mouseButton == "RightButton" then Arm() end
end)

ns.RegisterEvent("PLAYER_REGEN_DISABLED", function()
    if armedGUID then Disarm() end -- the watcher still ends a camera turn
end)
