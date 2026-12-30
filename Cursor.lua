-- QuestItemClick: Cursor
-- Shows the quest item's icon at the cursor while a right-click would use it on the mob under the cursor.
--
-- The cursor itself can't be changed: SetCursor does nothing while the mouse is over the game world. So this is an icon
-- that follows it. It asks the same questions as the click (ns.KeepsNormalClick, ns.FindMouseoverItem), so it never
-- promises something the click doesn't do.

local _, ns = ...

local ICON_SIZE = 26
local OFFSET_X, OFFSET_Y = 18, -14 -- from the cursor's tip to the icon's top left corner, so the cursor stays visible
local RECHECK = 0.2                -- seconds between looking again at the same mob (objective done, cooldown over)
local GONE_GRACE = 0.3             -- seconds without a mob under the cursor before this stops

local icon = CreateFrame("Frame", nil, UIParent)
icon:SetSize(ICON_SIZE, ICON_SIZE)
icon:SetFrameStrata("TOOLTIP")
icon:EnableMouse(false)
icon:Hide()

local border = icon:CreateTexture(nil, "BACKGROUND")
border:SetAllPoints()
border:SetColorTexture(0, 0, 0, 1)

local texture = icon:CreateTexture(nil, "ARTWORK")
texture:SetPoint("TOPLEFT", 1, -1)
texture:SetPoint("BOTTOMRIGHT", -1, 1)
texture:SetTexCoord(0.07, 0.93, 0.07, 0.93) -- without the icon's own border

local watcher = CreateFrame("Frame") -- runs only while a mob that matters is under the cursor
watcher:Hide()

local current         -- the item a right-click would use now
local nextLook = 0
local goneAt

local function Stop()
    watcher:Hide()
    icon:Hide()
    current, goneAt = nil, nil
end

-- Unit frames also count as "mouseover", but a click there goes to the frame and not to us.
local function IsOverWorld()
    if not GetMouseFoci then return true end
    local focus = GetMouseFoci()[1]
    return not focus or focus == WorldFrame
end

watcher:SetScript("OnUpdate", function()
    local now = GetTime()
    if not (ns.db.enabled and ns.db.cursorIcon) then
        Stop()
        return
    end
    if not UnitExists("mouseover") then
        -- No event tells that the mouse left the mob. Holding a mouse button also drops it, without a new event after.
        icon:Hide()
        if IsMouseButtonDown() then
            goneAt = nil
        else
            goneAt = goneAt or now
            if now - goneAt > GONE_GRACE then Stop() end
        end
        return
    end
    goneAt = nil

    if ns.KeepsNormalClick() then -- also in combat: nothing below runs there
        icon:Hide()
        return
    end
    if now >= nextLook then
        nextLook = now + RECHECK
        local item, waiting = ns.FindMouseoverItem()
        if not item and not waiting then
            Stop()
            return
        end
        current = item
        if item then texture:SetTexture(C_Item.GetItemIconByID(item.id)) end
    end
    if not current or not IsOverWorld() then
        icon:Hide()
        return
    end

    local x, y = GetCursorPosition()
    local scale = UIParent:GetEffectiveScale()
    icon:ClearAllPoints()
    icon:SetPoint("TOPLEFT", UIParent, "BOTTOMLEFT", x / scale + OFFSET_X, y / scale + OFFSET_Y)
    icon:Show()
end)

ns.RegisterEvent("UPDATE_MOUSEOVER_UNIT", function()
    if not (ns.db.enabled and ns.db.cursorIcon) then return end
    current, nextLook = nil, 0
    watcher:Show()
end)
