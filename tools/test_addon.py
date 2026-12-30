"""Runs the addon's own files in a simulated client (Lua 5.1, what WoW uses). No game needed.

    pip install lupa
    python tools/test_addon.py

It checks the rules in AGENTS.md: when the item is used, when a right-click stays normal, and that nothing protected
is called in combat. It can't tell whether the real game agrees: test in game before a release.
"""
import sys
from pathlib import Path
from lupa import lua51

ROOT = Path(__file__).resolve().parent.parent
FILES = ['Compat.lua', 'Core.lua', 'Items.lua', 'Click.lua', 'ChangelogData.lua', 'Changelog.lua']
SRC={f: (ROOT/f).read_text(encoding='utf8') for f in FILES}
MOCK=r'''
W={now=100,combat=false,x=0,y=0,rmb=false,look=false,mod=false,used={},normal=0,out={},frames={},bound=nil,
 bags={},quests={},unit=nil,api={},range={},cd={},loot=false,secret=false}
local W=W
strsplit=function(sep,s) local t={} for p in (s..sep):gmatch("(.-)"..sep) do t[#t+1]=p end return unpack(t) end
DEFAULT_CHAT_FRAME={AddMessage=function(_,s) W.out[#W.out+1]=s end}
GetBuildInfo=function() return '','','',16001 end CopyTable=function() return {} end C_Timer={After=function() end}
C_AddOns={GetAddOnMetadata=function() return '@project-version@' end}
Enum={TooltipDataLineType={QuestObjective=8,QuestTitle=17,QuestPlayer=18},ItemClass={Questitem=12}}
NUM_BAG_SLOTS=4 SPELL_FAILED_BAD_TARGETS="Invalid target" SlashCmdList={} UIParent={}
GetTime=function() return W.now end
InCombatLockdown=function() return W.combat end
IsModifierKeyDown=function() return W.mod end
IsMouseButtonDown=function(b) return b=="RightButton" and W.rmb end
IsMouselooking=function() return W.look end
MouselookStart=function() W.look=true end  MouselookStop=function() W.look=false end
SpellIsTargeting=function() return false end GetCursorInfo=function() end
GetCursorPosition=function() return W.x,W.y end
UnitExists=function(u) return u=="mouseover" and W.unit~=nil and not W.look end
UnitIsPlayer=function() return W.unit and W.unit.player or false end
SECRET=setmetatable({},{__concat=function() error("SECRET VALUE USED") end})
issecretvalue=function(v) return v==SECRET end
UnitGUID=function(u) if UnitExists(u) then if W.secret then return SECRET end return "Creature-0-1-2-3-"..W.unit.npc.."-"..(W.unit.spawn or "A") end end
UnitName=function(u) return u=="player" and "Me" or W.unit and "Mob" end
CanLootUnit=function(g) if g==SECRET then error("SECRET VALUE USED") end return W.loot end
C_CVar={GetCVar=function() return "1" end}
C_QuestLog={GetNumQuestLogEntries=function() return #W.quests end,GetInfo=function(i) return {questID=W.quests[i].id,isHeader=false} end,
 IsComplete=function(id) for _,q in ipairs(W.quests) do if q.id==id then return q.done end end end}
GetQuestLogSpecialItemInfo=function(i) return W.quests[i].item end
C_Item={GetItemInfoInstant=function(id) return id,1,1,1,1,W.class and W.class[id] or 12 end,GetItemSpell=function(id) return not(W.nospell and W.nospell[id]) and "s" or nil end,
 IsEquippableItem=function() return false end,IsItemInRange=function(id) return W.range[id] end,GetItemNameByID=function(id) return "Item"..id end}
C_Container={GetContainerNumSlots=function(b) return b==0 and #W.bags or 0 end,GetContainerItemID=function(b,s) return W.bags[s] end,
 GetContainerItemCooldown=function(b,s) return W.cd[W.bags[s]] or 0,W.cd[W.bags[s]] and 30 or 0 end}
ItemLocation={CreateFromBagAndSlot=function(_,b,s) return {slot=s} end}
C_QuestItemUse={CanUseQuestItemOnObject=function(l) return W.api[W.bags[l.slot]] or false end}
C_TooltipInfo={GetUnit=function() return {lines=W.unit.lines or {}} end}
local function protect() if W.combat then error("PROTECTED ACTION IN COMBAT",3) end end
CreateFrame=function(_,name,_,tpl)
 local f={a={},ev={},s={},shown=true} W.frames[#W.frames+1]=f
 for _,m in ipairs{"SetSize","SetPoint","SetAlpha","EnableMouse","RegisterForClicks"} do f[m]=function() end end
 function f:SetAttribute(k,v) protect() self.a[k]=v end function f:GetAttribute(k) return self.a[k] end
 function f:SetScript(k,v) self.s[k]=v end function f:Show() self.shown=true end function f:Hide() self.shown=false end
 function f:RegisterEvent(e) self.ev[e]=true end function f:UnregisterAllEvents() self.ev={} end
 if name then _G[name]=f end return f end
W.busy=function() for _,f in ipairs(W.frames) do if f.s.OnUpdate and f.shown then return true end end end
SetOverrideBindingClick=function(o,p,k,n) protect() W.bound=n end
ClearOverrideBindings=function() protect() W.bound=nil end
function fire(e,...) for _,f in ipairs(W.frames) do if f.ev[e] then f.s.OnEvent(f,e,...) end end end
function tick(dt) W.now=W.now+(dt or .02) for _,f in ipairs(W.frames) do if f.shown and f.s.OnUpdate then f.s.OnUpdate(f,dt or .02) end end end
local target
local function click(down) local b=QuestItemClickButton b.s.PreClick(b,"LeftButton",down)
 if not down and b.a.type=="item" and UnitExists(b.a.unit) then W.used[#W.used+1]=b.a.item end
 b.s.PostClick(b,"LeftButton",down) end
function press() W.rmb=true fire("GLOBAL_MOUSE_DOWN","RightButton") target=W.bound if target then click(true) else W.normal=W.normal+1 end end
function release() W.rmb=false fire("GLOBAL_MOUSE_UP","RightButton") if target and W.bound then click(false) end target=nil tick() tick(.2) end
function qclick() press() tick() release() end
function clean() return W.bound==nil and not W.look and QuestItemClickButton.a.type==nil and not W.busy() end
function T(id,done) return {type=17,id=id},{type=8,completed=done} end
function lines(id,done) local a,b=T(id,done) return {a,b} end
'''
fails=0
def case(name,setup,check,src=SRC):
    global fails
    L=lua51.LuaRuntime(); L.execute(MOCK); load=L.eval('function(s,n) NS=NS or {} assert(loadstring(s,n))("QuestItemClick",NS) end')
    for f in FILES: load(src[f],f)
    L.execute('fire("ADDON_LOADED","QuestItemClick") fire("PLAYER_LOGIN")')
    try: L.execute(setup); r=L.eval('('+check+') and clean()')
    except Exception as e: r=False; print('    '+str(e).splitlines()[0])
    if not r: fails+=1
    print('ok  ' if r else 'FAIL',name)
    return r
Q='W.bags={50} W.quests={{id=1,item=50}} W.unit={npc="9",lines=lines(1)} W.range[50]=true '
U='#W.used==1 and W.used[1]=="item:50"'; N='#W.used==0 and W.normal==1'
case('game match uses item','W.bags={50} W.unit={npc="9"} W.api[50]=true qclick()',U)
case('quest tooltip fallback',Q+'qclick()',U)
case('out of range still ours',Q+'W.range[50]=false qclick()',U)
case('invalid target -> normal',Q+'W.range[50]=nil qclick()',N)
case('unrelated mob -> normal',Q+'W.unit.lines={} qclick()',N)
case('objective done -> normal',Q+'W.unit.lines=lines(1,true) qclick()',N)
case('party member quest only -> normal',Q+'W.unit.lines={{type=17,id=1},{type=18,leftText="Bob"},{type=8}} qclick()',N)
case('right item of two','W.bags={49,50} W.quests={{id=2,item=49},{id=1,item=50}} W.unit={npc="9",lines=lines(1)} W.range={[49]=true,[50]=true} qclick()',U)
case('unknown item, one fits','W.bags={50} W.quests={{id=1}} W.unit={npc="9",lines=lines(1)} W.range[50]=true qclick()',U)
case('unknown item, two fit -> normal','W.bags={49,50} W.quests={{id=1}} W.unit={npc="9",lines=lines(1)} W.range={[49]=true,[50]=true} qclick()',N)
case('player -> normal',Q+'W.unit.player=true qclick()',N)
case('lootable corpse -> normal',Q+'W.loot=true qclick()',N)
case('hidden GUID -> normal, no error',Q+'W.secret=true qclick()',N)
case('GUID hidden before release',Q+'press() W.secret=true release()','#W.used==0')
case('/qic with a hidden GUID',Q+'W.secret=true SlashCmdList.QUESTITEMCLICK("")','#W.out==1 and W.out[1]:find("hides this mob")~=nil')
case('cooldown -> normal',Q+'W.cd[50]=99 qclick()',N)
case('modifier -> normal',Q+'W.mod=true qclick()',N)
case('empty ground -> normal','qclick()',N)
case('in combat -> normal, no protected call',Q+'W.combat=true qclick()',N)
case('hold turns camera, no use',Q+'press() for i=1,20 do tick() end seen=W.look release()','seen and #W.used==0')
case('drag turns camera, no use',Q+'press() W.x=10 tick() seen=W.look release()','seen and #W.used==0')
case('combat starts mid-press',Q+'press() fire("PLAYER_REGEN_DISABLED") W.combat=true tick() release()','#W.used==0')
case('combat starts mid-turn',Q+'press() W.x=10 tick() fire("PLAYER_REGEN_DISABLED") W.combat=true tick() release()','#W.used==0')
case('mob changes before release',Q+'press() W.unit.spawn="B" release()','#W.used==0')
case('click eaten by a UI frame',Q+'W.rmb=true fire("GLOBAL_MOUSE_DOWN","RightButton") tick() W.rmb=false tick() tick(.2)','#W.used==0')
case('refused once -> normal after',Q+'qclick() fire("UI_ERROR_MESSAGE",1,"Invalid target") qclick()','#W.used==1 and W.normal==1')
case('other error keeps working',Q+'qclick() fire("UI_ERROR_MESSAGE",1,"Out of range.") qclick()','#W.used==2')
case('works again next click',Q+'qclick() qclick()','#W.used==2')
case('turned off -> normal',Q+'SlashCmdList.QUESTITEMCLICK("off") qclick()',N)
case('/qic explains',Q+'SlashCmdList.QUESTITEMCLICK("")','#W.out==4 and W.out[1]:find("right%-click uses Item50")~=nil')
case('/qic help','SlashCmdList.QUESTITEMCLICK("help")','#W.out==6')
case('whole changelog loads','data=NS.GetChangelogData()','#data>0')
print('--- broken copies, each must FAIL:')
real = fails
def broken(name, file, old, new, setup, check):
    assert old in SRC[file], old
    return case(name, setup, check, {**SRC, file: SRC[file].replace(old, new)})
passed = [broken('guid check removed', 'Click.lua', 'ns.Compat.GetUnitGUID("mouseover") ~= armedGUID', 'false', Q+'press() W.unit.spawn="B" release()', '#W.used==0'),
          broken('combat check removed', 'Click.lua', 'armedGUID or InCombatLockdown() or', 'armedGUID or', Q+'W.combat=true qclick()', N)]
passed.append(broken('hidden GUID check removed', 'Compat.lua', 'if issecretvalue and', 'if false and', Q+'W.secret=true qclick()', N))
ok = not real and not any(passed)
print('RESULT', 'all as expected' if ok else 'PROBLEMS')
sys.exit(0 if ok else 1)
