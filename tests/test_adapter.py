"""Bartender4 host fixtures. No secure button implementation is needed here."""

from pathlib import Path

import pytest
from lupa.lua51 import LuaRuntime

ADAPTER = Path(__file__).parents[1] / "Adapter.lua"


@pytest.fixture
def run():
    lua = LuaRuntime(unpack_returned_tuples=True)
    lua.execute("""
        ns, UIParent, Bartender4 = {}, {}, {}
        current, combat, interface = true, false, 16001
        lookups, scans, syncs, installs, unregisters = 0, 0, 0, 0, 0
        buttons, hooks, scripts = {}, {}, {}
        secret = setmetatable({}, {__index=function() error("secret indexed") end})
        function issecretvalue(v) return rawequal(secret, v) end
        function GetBuildInfo() return nil, nil, nil, interface end
        function InCombatLockdown() return combat end
        function noop() end
        function hooksecurefunc(bar, method, callback)
            assert(not combat and bar.isBar and bar~=UIParent and type(bar[method])=="function")
            hooks[bar]=hooks[bar] or {}
            assert(not hooks[bar][method], "duplicate hook")
            hooks[bar][method]=callback
            local original=bar[method]
            bar[method]=function(...)
                original(...)
                callback(...)
            end
        end
        function CreateFrame(kind, name, parent, template)
            assert(kind=="Frame" and not name and not template and not combat)
            assert(not worker)
            worker={SetScript=function(_,script,fn) scripts[script]=fn end}
            return worker
        end
        function makeBar(width,height)
            return {
                isBar=true, width=width, height=height, measures=0,
                GetSize=function(self)
                    self.measures=self.measures+1
                    return self.width,self.height
                end,
                GetWidth=function() return 1 end, GetHeight=function() return 1 end,
                IsForbidden=function(self) return self.forbidden or false end,
                IsVisible=function(self) return not self.hidden end,
                UpdateButtonLayout=function(self,w,h) self.width,self.height=w,h end,
                SavePosition=noop, LoadPosition=noop, SetConfigScale=noop,
                StartMoving=noop, SetPoint=noop,
            }
        end
        function button(name,bar)
            local b={
                parent=bar, name=name,
                IsForbidden=function(self) return self.forbidden or false end,
                GetName=function(self) return self.name end,
                GetParent=function(self) return self.parent end,
                HookScript=error, SetScript=error, SetAttribute=error, GetAttribute=error,
            }
            buttons[b]=true
            if type(name)=="string" then _G[name]=b end
            return b
        end
        function library()
            local lib={}
            function lib:GetAllButtons()
                assert(self==lib and not combat)
                scans=scans+1
                local copy={}
                for b in pairs(buttons) do copy[b]=true end
                return copy
            end
            function lib.RegisterCallback(receiver,event,callback)
                assert(receiver~=lib and type(receiver)=="table" and event=="OnButtonCreated")
                assert(type(callback)=="function" and not lib.callback)
                lib.receiver, lib.callback=receiver, callback
                installs=installs+1
            end
            function lib.UnregisterCallback(receiver,event)
                assert(receiver==lib.receiver and event=="OnButtonCreated")
                unregisters=unregisters+1
                lib.callback=nil
            end
            return lib
        end
        lab=library()
        LibStub={GetLibrary=function(self,name,silent)
            lookups=lookups+1
            assert(self==LibStub and name=="LibActionButton-1.0" and silent==true)
            return lab
        end}
        ctx={host="Bartender4",IsCurrent=function() return current end,
            SyncLaunchers=function()
                assert(current and not combat)
                syncs=syncs+1
                last=A.GetLaunchers(ctx)
            end}
        function start()
            assert(A.IsAvailable({host="Bartender4"})==true)
            assert(A.OnEnable(ctx)~=false)
            last=A.GetLaunchers(ctx)
            syncs=0
        end
        function created(b) lab.callback("OnButtonCreated",b) end
    """)
    lua.execute(ADAPTER.read_text(encoding="utf-8"), "NextBartender4", lua.globals().ns)
    lua.execute("A=ns.Adapter")
    return lua.execute


def test_lazy_availability_requires_host_and_live_lab_api(run):
    run("""
        assert(lookups==0 and scans==0 and not worker and next(hooks)==nil)
        local host,lib=Bartender4,lab
        Bartender4=nil; assert(A.IsAvailable({})==false)
        C_AddOns={IsAddOnLoaded=function(name) assert(name=="Bartender4"); return true,false end}
        assert(A.IsAvailable({})==false)
        C_AddOns.IsAddOnLoaded=function() return true,true end
        assert(A.IsAvailable({})==true)
        Bartender4=host; host.IsEnabled=function() return false end
        assert(A.IsAvailable({})==false)
        host.IsEnabled=nil
        lab=nil; assert(A.IsAvailable({})==false)
        lab={GetAllButtons=noop}; assert(A.IsAvailable({})==false)
        lab=lib; interface=120106; assert(A.IsAvailable({})==false)
        interface=120107; assert(A.IsAvailable({})==true)
        interface=16001; assert(A.IsAvailable({})==true and scans==0 and installs==0)
        LibStub.GetLibrary=error; assert(A.IsAvailable({})==false)
    """)


def test_only_registered_global_buttons_and_fresh_plain_records(run):
    run("""
        local bar=makeBar(44,462)
        local one=button("BT4Button1",bar)
        button("BT4Button121",bar)
        button("Other1",bar); button("BT4Button1Tail",bar)
        button("BT4Button42",bar).forbidden=true
        button("BT4Button17",bar); BT4Button17={}
        button("BT4Button6",bar); BT4Button6=nil
        button("BT4Button2",bar).GetName=error
        button("BT4Button3",bar).IsForbidden=error
        button(secret,bar); buttons[secret]=true
        start()
        assert(#last==2 and last[1].name=="BT4Button1" and last[2].name=="BT4Button121")
        assert(not getmetatable(last) and not getmetatable(last[1]))
        for _,item in ipairs(last) do
            assert(item.direction=="vertical")
            for key,v in pairs(item) do
                assert((key=="name" or key=="direction") and type(v)=="string")
            end
        end
        last[1].name="changed"; last[2]=nil
        local r=A.GetLaunchers(ctx)
        assert(#r==2 and r[1].name=="BT4Button1")
        BT4Button1=nil; assert(#A.GetLaunchers(ctx)==1)
        BT4Button1=one; one.forbidden=true; assert(#A.GetLaunchers(ctx)==1)
        assert(scans==1 and installs==1 and not hooks[one])
    """)


def test_one_snapshot_of_lab_and_one_measurement_per_bar_per_read(run):
    run("""
        local bar=makeBar(460,44)
        for i=1,250 do button("BT4Button"..i,bar) end
        start()
        local before=bar.measures
        for i=1,10 do
            local r=A.GetLaunchers(ctx)
            assert(#r==240 and r[1].name=="BT4Button1" and r[240].name=="BT4Button240")
            assert(r[1].direction=="horizontal")
        end
        assert(bar.measures==before+10 and scans==1 and installs==1)
        assert(not worker)
    """)


def test_layout_save_restore_and_scale_refresh_immediately_without_axis_change(run):
    run("""
        local bar=makeBar(46,460)
        button("BT4Button12",bar); button("BT4Button13",bar)
        start()
        bar:UpdateButtonLayout(460,46)
        assert(syncs==1 and last[2].direction=="horizontal")
        bar:SavePosition(); assert(syncs==2)
        bar:LoadPosition(); assert(syncs==3)
        bar:SetConfigScale(.75); assert(syncs==4)
        bar:UpdateButtonLayout(44,44); assert(syncs==5 and not last[1].direction)
        bar:UpdateButtonLayout(nil,35); assert(not last[2].direction)
        bar:UpdateButtonLayout(secret,42); assert(not last[1].direction)
        bar:UpdateButtonLayout(0,42); assert(not last[1].direction)
        bar:UpdateButtonLayout(0/0,45); assert(not last[1].direction)
        bar:UpdateButtonLayout(1,math.huge); assert(not last[1].direction)
        bar:UpdateButtonLayout(20,40); assert(last[1].direction=="vertical")
        assert(scans==1 and installs==1)
    """)


def test_profile_creation_reparent_and_global_replacement(run):
    run("""
        start()
        local a,b=makeBar(40,430),makeBar(400,42)
        created(button("SomethingElse3",a))
        assert(syncs==0 and not hooks[a])
        local old=button("BT4Button12",a)
        created(old); assert(syncs==1 and last[1].direction=="vertical")
        created(old); assert(syncs==1)
        old.parent=UIParent; a:UpdateButtonLayout(12,12)
        assert(#last==1 and not last[1].direction)
        old.parent=b; assert(A.GetLaunchers(ctx)[1].direction=="horizontal")
        local before=syncs
        a:SavePosition(); assert(syncs==before)
        b:SavePosition(); assert(syncs==before+1)
        local new=button("BT4Button12",a); created(new)
        assert(#last==1 and last[1].direction==nil)
        a:UpdateButtonLayout(30,300)
        assert(last[1].direction=="vertical" and scans==1)
        before=syncs; b:LoadPosition(); assert(syncs==before)
    """)


def test_forbidden_bar_and_faults_leave_usable_buttons_without_direction(run):
    run("""
        local bad=makeBar(2,3); bad.forbidden=true
        button("BT4Button1",bad)
        local other=makeBar(2,3); other.GetSize=error
        button("BT4Button2",other)
        button("BT4Button3",bad).GetParent=error
        button("BT4Button4",UIParent)
        button("BT4Button5",makeBar(444,44))
        start()
        assert(#last==5 and not hooks[bad])
        for i=1,4 do assert(last[i].direction==nil) end
        assert(last[5].direction=="horizontal")
        bad.forbidden=false; assert(A.GetLaunchers(ctx)[1].direction=="vertical")
        bad.forbidden=true; bad:SavePosition(); assert(syncs==0)
    """)


def test_combat_and_retired_callbacks_inert_and_hooks_reused(run):
    run("""
        local bar=makeBar(44,450)
        button("BT4Button1",bar)
        start()
        local stale=lab.callback
        combat=true; bar:UpdateButtonLayout(450,44); created(button("BT4Button15",bar))
        assert(syncs==0 and scans==1 and #A.GetLaunchers(ctx)==0)
        combat=false; local r=A.GetLaunchers(ctx)
        assert(#r==2 and r[1].direction=="horizontal")
        current=false; bar:LoadPosition(); created(button("BT4Button21",bar))
        assert(syncs==0 and #A.GetLaunchers(ctx)==0)
        A.OnDisable(); A.OnDisable(); assert(unregisters==1)
        current=true; bar:SavePosition(); stale("OnButtonCreated",button("BT4Button2",bar))
        assert(syncs==0 and #A.GetLaunchers(ctx)==0)
        start(); assert(#last==4 and installs==2)
        stale("OnButtonCreated",button("BT4Button22",bar))
        assert(syncs==0 and #A.GetLaunchers(ctx)==4)
        bar:SavePosition(); assert(syncs==1)
    """)


def test_host_failure_and_library_replacement_are_recoverable(run):
    run("""
        local bar=makeBar(60,40)
        button("BT4Button4",bar)
        local good=lab.GetAllButtons
        lab.GetAllButtons=error; assert(A.OnEnable(ctx)==false)
        lab.GetAllButtons=good
        local register=lab.RegisterCallback
        lab.RegisterCallback=error; assert(A.OnEnable(ctx)==false)
        lab.RegisterCallback=register; start()
        local old=lab.callback
        lab=library(); buttons={}
        button("BT4Button98",makeBar(30,66))
        local r=A.GetLaunchers(ctx)
        assert(#r==1 and r[1].name=="BT4Button98")
        old("OnButtonCreated",button("BT4Button7",bar)); bar:LoadPosition()
        assert(syncs==0 and installs==2)
    """)


def test_snap_and_free_drag_intermediate_positions_and_final_save(run):
    run("""
        local bar=makeBar(44,462)
        button("BT4Button4",bar)
        start()
        bar:SetPoint()
        assert(syncs==0 and not worker)
        -- SimpleSticky moves the bar via SetPoint, including snap corrections.
        bar.isMoving=true
        bar:SetPoint(); assert(syncs==1 and not worker)
        bar:SetPoint(); assert(syncs==2 and not worker)
        bar:SavePosition(); bar.isMoving=nil
        assert(syncs==3)
        -- Native motion sets isMoving just after StartMoving returns.
        bar:StartMoving()
        bar.isMoving=true
        local sample=assert(scripts.OnUpdate)
        sample(); sample(); assert(syncs==5 and scans==1)
        bar:SavePosition()
        assert(syncs==6 and not scripts.OnUpdate)
        bar.isMoving=nil
        sample(); assert(syncs==6)
    """)


def test_drag_stops_on_hide_combat_cancellation_disable_and_stale_generation(run):
    run("""
        local bar=makeBar(30,300)
        button("BT4Button1",bar)
        start()
        local function drag()
            bar.isMoving=true
            bar:StartMoving()
            return assert(scripts.OnUpdate)
        end
        local step=drag()
        bar.hidden=true; step(); assert(not scripts.OnUpdate and syncs==0)
        bar.hidden=false
        step=drag(); combat=true; step(); assert(not scripts.OnUpdate and syncs==0)
        combat=false
        step=drag(); bar.isMoving=nil; step(); assert(not scripts.OnUpdate)
        step=drag(); current=false; step(); assert(not scripts.OnUpdate)
        current=true; step=drag(); A.OnDisable(); assert(not scripts.OnUpdate)
        start(); local nextStep=drag()
        step(); assert(syncs==0 and scripts.OnUpdate==nextStep)
        nextStep(); assert(syncs==1)
        bar:SavePosition(); assert(not scripts.OnUpdate)
    """)


def test_no_stale_context_or_reentrant_refresh_on_creation(run):
    run("""
        local bar=makeBar(440,44)
        button("BT4Button12",bar)
        start()
        assert(A.OnEnable(ctx)~=false and scans==1 and installs==1)
        ctx.SyncLaunchers=function()
            syncs=syncs+1
            if syncs==1 then bar:LoadPosition() end
            error("failed bridge")
        end
        bar:SavePosition()
        assert(syncs==1)
        bar:SavePosition()
        assert(syncs==2)
        assert(#A.GetLaunchers({})==0)
        lab.UnregisterCallback=error
        local old=lab.callback
        A.OnDisable()
        old("OnButtonCreated",button("BT4Button13",bar))
        assert(syncs==2 and #A.GetLaunchers(ctx)==0)
    """)



def test_bad_foreign_method_lookup_does_not_break_other_launchers(run):
    run("""
        local broken=setmetatable({},{__index=function() error("unloaded") end})
        local original=lab
        lab=broken; assert(A.IsAvailable({})==false)
        lab=original
        buttons[broken]=true
        button("BT4Button4",broken)
        button("BT4Button5",makeBar(100,30))
        start()
        assert(#last==2 and not last[1].direction and last[2].direction=="horizontal")
        created(broken); assert(syncs==0)
    """)


def test_failed_replacement_scan_is_retried_and_button_is_never_its_own_bar(run):
    run("""
        start()
        local replacement=library()
        local scan=replacement.GetAllButtons
        replacement.GetAllButtons=error
        lab=replacement
        assert(#A.GetLaunchers(ctx)==0)
        local b=button("BT4Button18",nil)
        b.parent=b; b.GetSize=function() return 410,30 end; b.UpdateButtonLayout=noop
        replacement.GetAllButtons=scan
        local r=A.GetLaunchers(ctx)
        assert(#r==1 and r[1].name=="BT4Button18" and not r[1].direction and not hooks[b])
    """)
