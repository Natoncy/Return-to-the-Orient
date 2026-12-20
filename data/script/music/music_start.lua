-- Starts the Orient background music. Run every 2 s by trigger 1404005236 (ConditionTimer). The timer fires on
-- the same game tick for every player, and nothing in here touches the game state, so this is multiplayer safe.
--
-- Play_Background_Music (Audio 1404000854) is posted once per loaded game. From then on Wwise alone decides whether
-- the music is audible: the bank's switch containers follow the game's own states ST_region (Natoncy_Orient =
-- StateChoice 1404005235, set by the engine while this player looks at an Orient session) and ST_screen (game view
-- only). No script or trigger reacts to session changes any more.
-- The Play event stops a running instance first, so posting it twice can never stack two copies of the music.

local KEY = "ReturntoOrient_Music"
local PLAY, STOP = 1404000854, 1404000857
local GameLeft_ID = 63 -- UI state that is left when the game is closed to the main menu or another save is loaded

-- The "already started" flag lives in the hook's closure: the event table is known to survive for as long as Anno
-- runs, so this works without relying on anything else.
local hook = event.OnLeaveUIState[KEY]
if hook == nil then
  local started = false

  local function onLeave(UILeft_ID)
    if UILeft_ID == GameLeft_ID then
      game.playSound(STOP)
      started = false -- the next game posts Play again
    end
  end

  hook = function(UILeft_ID)
    if UILeft_ID == KEY then -- asked by this script, not by the game: "may I start?"
      if started then
        return false
      end
      started = true
      return true
    end
    -- separate function with pcall: an error inside an event callback crashes the game without a Lua error
    local status, err = pcall(onLeave, UILeft_ID)
    if status == false then
      print(KEY, "ERROR in OnLeaveUIState: " .. tostring(err))
    end
  end

  event.OnLeaveUIState[KEY] = hook
end

if hook(KEY) then
  game.playSound(PLAY)
end
