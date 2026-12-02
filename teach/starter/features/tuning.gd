extends RefCounted
## The turret's numbers: the same lines as the game's godot/features/tuning.gd (the game's test_teach_sync.gd
## compares them), so the code you write here behaves as it does in Lanternfall.

const TICK_HZ := 60

## Turrets (Assignment 9, CHANGE-BRIEF R1-R10). One tile is 24 px; the brain measures in tiles.
const TILE_PX := 24.0
const TURRET_ACQUIRE_TILES := 6.0
const TURRET_RELEASE_TILES := 8.0
const TURRET_TURN_DEG := 4.0
const TURRET_FIRE_ERROR_DEG := 6.0
## Ticks from one shot to the next, the shot's own tick included: shots at t and t + 45 at the earliest.
const TURRET_FIRE_COOLDOWN_TICKS := 45
const TURRET_BASE_DAMAGE := 2.0
const TURRET_CARD_A_BONUS := 0.2
const TURRET_CARD_B_BONUS := 0.3
const TURRET_HP := 6
const TURRET_RADIUS := 8.0
const TURRET_IFRAME_TICKS := 48
const TURRET_TRACER_TICKS := 4
## Deploying (CHANGE-BRIEF P2, R7): ticks from one deploy to the next, the deploy's own tick included.
const TURRET_DEPLOY_COOLDOWN_TICKS := 300
const TURRET_CAP_START := 1
const TURRET_CAP_MAX := 3
const TURRET_MOUNT_MAX := 2
