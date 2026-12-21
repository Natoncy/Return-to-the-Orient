local TARGET_SESSION = 1404000000 -- your session
local UNLOCK         = 1404000859 -- https://github.com/anno-mods/AddCustomMusic/blob/main/XML/assets_region_unlock.xml
local MUSIC_START    = 1404000854 -- https://github.com/anno-mods/AddCustomMusic/blob/main/XML/audio/assets_audios.xml
local MUSIC_STOP     = 1404000857
local KEY            = "ReturntoOrient_Music" -- change to custom key when using, also change the name of globals or there will be incompatibilities!

local function log(...)
  print(KEY, ...)
end

local function update()
  local guid = tonumber(session.getSessionGUID())
  local unlocked = ts.Unlock.GetIsUnlocked(UNLOCK)
  log("current session:", tostring(guid), ", unlock present: ", tostring(unlocked))

  if guid == TARGET_SESSION and unlocked then
    game.playSound(MUSIC_START)
  else
    game.playSound(MUSIC_STOP)
  end
end

local function safe(f, ...)
  local ok, err = pcall(f, ...)
  if not ok then print(KEY, "ERROR", tostring(err)) end
end


-- once per player in multiplayer
if not g_LuaScriptBlockers[KEY] then
  g_LuaScriptBlockers[KEY] = true
  system.start(function()
    system.waitForGameTimeDelta(5000)
    g_LuaScriptBlockers[KEY] = nil
  end)

  -- global
  ReturntoOrient_OnEnter = ReturntoOrient_OnEnter or function()
    safe(update)
  end

  local registered = false
  for _, f in ipairs(event.OnSessionEnter) do
    if f == ReturntoOrient_OnEnter then registered = true end
  end
  if not registered then
    table.insert(event.OnSessionEnter, ReturntoOrient_OnEnter)
  end

  event.OnLeaveUIState[KEY] = function(id)
    if id == 63 then
      safe(game.playSound, MUSIC_STOP)
    end
  end

  -- check after loading
  safe(update)
end