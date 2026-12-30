-- QuestItemClick: Compat
-- The ONLY place that knows which WoW client the addon runs on.
--
-- Supported: WoW Forever (Classic rules on the modern client, ## Interface 16xxx). Retail does this by itself.

local _, ns = ...

local Compat = {}
ns.Compat = Compat

local interface = select(4, GetBuildInfo()) or 0

Compat.interface = interface
Compat.isForever = interface >= 16000 and interface < 20000
Compat.flavor = Compat.isForever and "Forever" or "not supported"

---------------------------------------------------------------------------
-- Units
---------------------------------------------------------------------------

-- The unit's GUID, or nil if there is none or the game hides it from addons at the moment (a "secret value": comparing
-- it, splitting it or passing it on is an error). Use this, never UnitGUID itself.
function Compat.GetUnitGUID(unit)
    local guid = UnitGUID(unit)
    if issecretvalue and issecretvalue(guid) then return nil end
    return guid
end

---------------------------------------------------------------------------
-- Frames
---------------------------------------------------------------------------

-- A titled panel with a close button: the modern flat panel where it exists, else the classic one.
-- Returns the frame (with .TitleText and .insetTop/.insetSide/.insetBottom) and whether it is modern.
function Compat.CreatePanelFrame(name, title)
    local modern = not (C_XMLUtil and C_XMLUtil.GetTemplateInfo)
        or C_XMLUtil.GetTemplateInfo("DefaultPanelFlatTemplate") ~= nil
    local f = CreateFrame("Frame", name, UIParent, modern and "DefaultPanelFlatTemplate" or "BasicFrameTemplateWithInset")
    f.TitleText = (f.TitleContainer and f.TitleContainer.TitleText) or f.TitleText
    if not f.TitleText then
        f.TitleText = f:CreateFontString(nil, "OVERLAY", "GameFontHighlight")
        f.TitleText:SetPoint("TOP", 0, -5)
    end
    f.TitleText:SetText(title or "")
    if modern then
        local close = CreateFrame("Button", nil, f, "UIPanelCloseButtonDefaultAnchors")
        close:SetScript("OnClick", function() f:Hide() end)
        f.insetTop, f.insetSide, f.insetBottom = 22, 4, 3
    else
        f.insetTop, f.insetSide, f.insetBottom = 24, 6, 5
    end
    return f, modern
end
