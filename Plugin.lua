local _, NS = ...
local api = _G.NextConnectAPI
if type(api) ~= "table" or api.apiMajor ~= 1 or type(api.RegisterPlugin) ~= "function" then return end

api.RegisterPlugin({
    id="jacknine.next.bartender4", logicalSourceId="launcher:bartender4", title="Bartender4",
    version="1.0.0", apiMajor=1, minApiMinor=0,
    upstream={"Bartender4"}, interfaces={16001, 11509, 20506, 50504, 120107}, capabilities={"launcherBridge"},
}, NS.Adapter)
