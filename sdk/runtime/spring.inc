; Hook springboards (sb.asm): each hook site jumps to a fixed entry here, written once per game and never changed.
; The entry counts the threads inside the hook's code and runs it only while the host has it enabled; the code returns
; to the entry's tail, which runs the game's own displaced instructions. So the host can replace a hook's code while
; the game runs: disable it, wait for its count to reach 0, rewrite it, enable it (host.c hook_update).
; FROZEN: changing anything here (addresses, layout, sb.asm) needs a game restart. Keep it that way.
SPRING  equ 0x936b0c0        ; 4 entries of 0x40 (to 0x936b1c0, between the EV and WK caves)
SB_NT   equ SPRING+0x00
SB_LOAD equ SPRING+0x40
SB_EV   equ SPRING+0x80
SB_WK   equ SPRING+0xc0
SB_TAIL equ 0x18             ; an entry's tail: the hook's code jumps here when it is done
SBIN    equ 0xE7C2EE0        ; 4 x u32 threads inside hook i's code (nt, load, ev, wk)
SBEN    equ 0xE7C2EF0        ; 4 x u32 1 = run hook i's code (the host sets it; 0 = the game's own code only)
NT_BODY   equ 0x9369b00      ; the hooks' code (rewritten in place, so these never move)
LOAD_BODY equ 0x936ac40
EV_BODY   equ 0x936b040
WK_BODY   equ 0x936b200
; The always-on native-call hook (FruitBasket 0.2: added to a game that already has the four above, so it has its own
; springboard block and counters). FROZEN like the four: sb2.asm, SPRING2, SBIN2 / SBEN2, PP_BODY.
SPRING2 equ 0x936b9c0        ; 1 entry of 0x40 (sb2.asm): PLAYER_PED_ID's handler 0x707c1d0
SBIN2   equ 0xE7C2E98        ; u32 threads inside the always-on hook's code
SBEN2   equ 0xE7C2E9C        ; u32 1 = run it
PP_BODY equ 0x936ba00        ; its code (pp.asm, up to 0x1c0 bytes: to 0x936bbc0; pedswap's caves start at 0x936bca0)
