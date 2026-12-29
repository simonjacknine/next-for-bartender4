local _, NS = ...
local Adapter = {}
NS.Adapter = Adapter

local active
local watched = setmetatable({}, {__mode="k"})
local receiver = {}
local CREATED = "OnButtonCreated"

local function readable(value)
    return not issecretvalue or not issecretvalue(value)
end

local function object(value)
    return readable(value) and type(value) == "table"
end

local function lookup(obj, key)
    return obj[key]
end

local function method(obj, key)
    -- Frames and mixins can supply methods through a foreign __index.
    local ok, f = pcall(lookup,obj,key)
    if not ok or not readable(f) then return nil, true end
    if type(f) == "function" then return f end
end

local supported = {[16001]=true, [11509]=true, [20506]=true, [50504]=true, [120107]=true}

local function hostReady()
    if type(GetBuildInfo) ~= "function" then return false end
    local interface = select(4, GetBuildInfo())
    if not readable(interface) or not supported[interface] then return false end
    local host = _G.Bartender4
    if not readable(host) then return false end
    if host ~= nil then
        if not object(host) then return false end
        local enabled, failed = method(host, "IsEnabled")
        if failed then return false end
        if not enabled then return true end
        local ok, value = pcall(enabled, host)
        return ok and readable(value) and value == true
    end
    local check = C_AddOns and C_AddOns.IsAddOnLoaded or IsAddOnLoaded
    if type(check) ~= "function" then return false end
    local ok, loading, loaded = pcall(check, "Bartender4")
    return ok and readable(loading) and readable(loaded)
        and (loaded == true or (loaded == nil and loading == true))
end

local function library()
    if not object(LibStub) or not hostReady() then return end
    local getter = method(LibStub, "GetLibrary")
    if not getter then return end
    local ok, lab = pcall(getter, LibStub, "LibActionButton-1.0", true)
    if ok and object(lab) and method(lab,"GetAllButtons") and method(lab,"RegisterCallback") then
        return lab
    end
end

function Adapter.IsAvailable(probe)
    return library() ~= nil
end

local function current(s)
    return s and s == active and s.ctx.IsCurrent() == true
end

local function allowed(frame)
    if not object(frame) then return false end
    local forbidden, failed = method(frame,"IsForbidden")
    if failed then return false end
    if not forbidden then return true end
    local ok, value = pcall(forbidden,frame)
    return ok and readable(value) and not value
end

local function sync(s,reason)
    if not current(s) or s.syncing or InCombatLockdown() or (reason ~= "move" and library() ~= s.lab) then return end
    s.syncing = true
    pcall(s.ctx.SyncLaunchers,reason)
    s.syncing = nil
end

-- Post-hooks survive disablement. They never capture the context or a bar,
-- and only bars in the most recent read can request a refresh.
local function liveBar(s,bar)
    return current(s) and not InCombatLockdown() and s.bars[bar] and allowed(bar)
end

local function layout(bar)
    if liveBar(active,bar) then sync(active) end
end

-- SimpleSticky writes SetPoint on the bar for each move and snap correction.
-- The drag handle itself is a Button and is deliberately left alone.
local function snap(bar)
    if liveBar(active,bar) and readable(bar.isMoving) and bar.isMoving == true then sync(active,"move") end
end

-- Native movement has no intermediate callback. Run an unprotected, private
-- sampler for that drag only. BT4 sets isMoving just after StartMoving.
local worker, moving
local function stopDrag()
    if moving then
        moving = nil
        worker:SetScript("OnUpdate",nil)
    end
end

local function visible(bar)
    local check = method(bar,"IsVisible")
    if not check then return true end
    local ok, value = pcall(check,bar)
    return ok and readable(value) and value == true
end

local function freeDrag(bar)
    local s = active
    if not liveBar(s,bar) or type(CreateFrame) ~= "function" then return end
    worker = worker or CreateFrame("Frame")
    moving = bar
    worker:SetScript("OnUpdate",function()
        if active ~= s or moving ~= bar then return end
        if not liveBar(s,bar) or not readable(bar.isMoving) or bar.isMoving ~= true
            or not visible(bar) then return stopDrag() end
        sync(s,"move")
    end)
end

local function saved(bar)
    if moving == bar then stopDrag() end
    layout(bar)
end

local handlers = {
    UpdateButtonLayout=layout, SavePosition=saved, LoadPosition=layout,
    SetConfigScale=layout, StartMoving=freeDrag, SetPoint=snap,
}

local function observe(bar)
    local hooks = watched[bar]
    if not hooks then
        hooks = {}
        watched[bar] = hooks
    end
    for key, handler in pairs(handlers) do
        if not hooks[key] and method(bar,key) and type(hooksecurefunc) == "function" then
            local ok, result = pcall(hooksecurefunc,bar,key,handler)
            if ok and result ~= false then hooks[key] = true end
        end
    end
end

local function positive(n)
    return readable(n) and type(n) == "number" and n > 0 and n < math.huge
end

local function direction(bar)
    -- A locked Bartender bar can have a 1x1 anchor. Its custom GetSize
    -- measures the button layout, even when the drag handle is hidden.
    local ok, w, h = pcall(bar.GetSize,bar)
    if ok and positive(w) and positive(h) and w ~= h then
        return h > w and "vertical" or "horizontal"
    end
end

local function parent(button)
    local get = method(button,"GetParent")
    if not get then return end
    local ok, bar = pcall(get,button)
    if ok and object(bar) and bar ~= UIParent and not rawequal(bar,button) and allowed(bar)
        and method(bar,"GetSize") and method(bar,"UpdateButtonLayout") then return bar end
end

local function buttonName(button)
    if not allowed(button) then return end
    local get = method(button,"GetName")
    if not get then return end
    local ok, name = pcall(get,button)
    if ok and readable(name) and type(name) == "string" and #name <= 64
        and name:match("^BT4Button[1-9]%d*$") and readable(_G[name]) and rawequal(_G[name],button) then
        return name
    end
end

local function remember(s, button)
    local name = buttonName(button)
    if not name or rawequal(s.buttons[name],button) then return false end
    if not s.buttons[name] then
        s.names[#s.names+1] = name
        s.unsorted = true
    end
    s.buttons[name] = button
    return true
end

-- LAB returns a new set on every GetAllButtons call. Keep our own index
-- for this subscription and update it from the creation callback.
local function enumerate(s)
    local ok, registry = pcall(s.lab.GetAllButtons,s.lab)
    if not ok or not object(registry) then return false end
    s.buttons, s.names, s.rescan = {}, {}, nil
    for button in pairs(registry) do remember(s,button) end
    return true
end

local function created(token, button)
    local s = active
    if not current(s) or s.token ~= token then return end
    if InCombatLockdown() then
        s.rescan = true
    elseif library() == s.lab and remember(s,button) then
        sync(s)
    end
end

function Adapter.OnDisable()
    local s = active
    active = nil
    stopDrag()
    if s and method(s.lab,"UnregisterCallback") then
        pcall(s.lab.UnregisterCallback,receiver,CREATED)
    end
end

local function activate(ctx, lab)
    if not lab then return false end
    local token = {}
    local s = {ctx=ctx,lab=lab,token=token,bars={}}
    -- Keep the live context retryable if a replacement library is still
    -- initializing. Callbacks from the old library fail the identity check.
    if not enumerate(s) then return false end
    if active and active.lab == lab then Adapter.OnDisable() end
    -- CallbackHandler uses dot syntax with our own receiver. The token lets
    -- even a late callback from the same library reject a previous activation.
    local ok, result = pcall(lab.RegisterCallback,receiver,CREATED,function(_,button)
        created(token,button)
    end)
    if not ok or result == false then return false end
    if active then Adapter.OnDisable() end
    active = s
    return true
end

function Adapter.OnEnable(ctx)
    if not object(ctx) or not method(ctx,"IsCurrent") or not method(ctx,"SyncLaunchers")
        or not ctx.IsCurrent() or InCombatLockdown() then return false end
    local lab = library()
    if active and active.ctx == ctx and active.lab == lab then return true end
    return activate(ctx,lab)
end

local function bySlot(a,b)
    if #a == #b then return a < b end
    return #a < #b
end

function Adapter.GetLaunchers(ctx)
    local s = active
    local result = {}
    if not current(s) or s.ctx ~= ctx or InCombatLockdown() then return result end
    local lab = library()
    if not lab then return result end
    if s.lab ~= lab then
        if not activate(ctx,lab) then return result end
        s = active
    end
    if s.rescan and not enumerate(s) then return result end
    if s.unsorted then
        table.sort(s.names,bySlot)
        s.unsorted = nil
    end
    -- Read parents again on every pass. A profile edit can park a button
    -- under UIParent, then reuse it without firing OnButtonCreated again.
    local bars = {}
    for _, name in ipairs(s.names) do
        local button = s.buttons[name]
        if buttonName(button) == name then
            local bar = parent(button)
            if bar and not bars[bar] then
                observe(bar)
                bars[bar] = direction(bar) or true
            end
            local axis = bars[bar]
            result[#result+1] = {name=name, direction=axis ~= true and axis or nil}
            if #result == 240 then break end
        end
    end
    s.bars = bars
    return result
end
