-- LEGACY: no longer called by the mod (see music_start.lua). Only saves made before the state-driven music can still
-- hold the old SessionEnter trigger that runs this file; it is kept so those saves find it.
local session = session.getSessionGUID()

if (session == 1404000000) then
  if (ts.Unlock.GetIsUnlocked(1404000859) == true ) then
    game.playSound(1404000854)
  end
end


