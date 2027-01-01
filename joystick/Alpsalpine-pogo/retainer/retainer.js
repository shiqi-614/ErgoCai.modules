// The joystick module's retainer (joystick/Alpsalpine-pogo on the pogo mount, joystick/joystick-mount-pogo): a
// printed frame and a printed base, screwed together through the module board's corner holes into one cartridge
// that snaps into the case and comes out again without a tool. It replaces the module's M2 screws and standoffs,
// or its locating pins and magnets.
//
// - The base: a plate 1 mm thick on the keyboard board, the module board's outline, open over the contact pads
//   (x 9.6..12.4, |y| < 7.75); on it four spacers under the board's corner holes and a post under the stick. The
//   spacers hold the board 3.8 mm over the keyboard board, so the KTT50003 pins work at 3.8 mm, the top of their
//   3.50-3.80 range; a spigot under two of them, diagonally across, goes into the mount's hole (2.2 mm) and puts
//   the cartridge, and so the module's pins, on the contact pads. The other two stand over the screws that hold a
//   pogo seat down in a case through the mount's other two holes (ErgoCai Curved's seat, on posts on its floor, a
//   board of its own; the flat ErgoCai's keyboard board has nothing in them): 6 mm round, with a pocket from their
//   bottom over the M2 pan heads. The plate is open, too, over the pins of the seat's PA socket, which is on its
//   back and whose pins come up through it (on the flat ErgoCai, over nothing). The post, 5 mm across at the
//   board's centre and as tall as the spacers, takes a hard push on the stick (its push switch needs more than the
//   six pins' 2.4 N) before the board bends down into the pins. The board's back is free over the plate: the
//   stick's legs and locating pegs, the lowest things on it, reach 1.3 mm below the board, 2.5 mm over the keyboard
//   board. It prints upside down, on the spacers' and the post's tops, so they come out level.
// - The frame: four feet on the board's top round its corner holes (where the screw heads were), joined by a wall
//   round the board's edge, in the 1.6 mm between the board and the case's opening, from the board's bottom up to
//   the cover; it is open only over the hook arms and round the levers. A column over each foot carries the
//   cover, and two M2 x 12 countersunk machine screws (ISO 7046 / DIN 965), at the corners with the spigots, go down
//   from the cover's top through the columns, the feet and the board's holes into brass heat-set inserts in the
//   spacers, their heads flush, so the cartridge can be taken apart and put together again as often as needed.
// - A hook arm on each short side: at the pin end (the column of pins at x 11, where their 2.4 N pushes up) and at
//   the far end, so the cartridge is held at both ends and cannot turn. Each lies in the frame's plane, rooted at
//   one end; its hook reaches out under the edge of the case's top layer. The middle layer's opening is 1 mm wider
//   than the top layer's (ErgoCai.ts: right_middle cuts modules.joystick with expand 2.5 against 1.5), which leaves
//   that edge as a ledge. Pushed straight down, the hooks' ramps bend the arms in until they spring out under the
//   ledge, and the spigots go into their holes. Squeezing the two levers toward each other (one at each end, up
//   through the cover) bends them in again to lift the cartridge out. The arms bend sideways, along the print's
//   layers, not across them. The hooks reach `--clamp` (0.1 mm) higher than the ledge, so the frame is a little
//   bent when fitted and keeps the cartridge down.
// - A cover over it all, flush with the case's top, fills the top layer's opening but for a round hole the stick's
//   cap moves in, 13.8 mm from the shaft, the levers' slots and the screws' holes. From the module's 3D model, the
//   cap's skirt is 12.0 mm round at 9.1 mm over the board, and the stick's housing stays inside 10.1 mm above 5 mm;
//   tilted 25 degrees about a pivot 3 to 8 mm up (the stick's own is not known), the skirt sweeps out to about
//   13.5-13.8 mm where the cover is. Posts at the rim's corners and the arms' roots hold it. It hides the board.
//
// Writes binary STLs in mm (the frame; the base) and, with --glb, a glTF binary of the frame and the base in place (metres, y up, as glTF has it) for ergogen-gui's 3D view, as an assembly part at the
// joystick module with z = the board's top (13.4 in ErgoCai.ts: the keyboard board's top 8.0 + 3.8 + 1.6). With
// --step, a STEP of the frame (tessellated, as tools/mesh.js writes them for cup.js too, which KiCad reads
// and ergogen-gui's OpenCascade does not). All in the joystick board's frame as KiCad places a footprint's 3D
// model: z up, the board's top at z = 0, x as the board's x and y as the board's -y (KiCad's y points down), the
// stick's shaft at x = y = 0.
//
// usage: node retainer.js [--spacer <mm>] [--clamp <mm>] [--out <frame.stl>] [--base-out <base.stl>]
//                         [--glb <file.glb>] [--step <file.step>]
//   manifold-3d (npm install in this folder; or MANIFOLD=<a node_modules folder that has it>)
//
// What the numbers rest on (the board and its holes: joystick/Alpsalpine-pogo; the case: ErgoCai.ts):
// - the board: x -14.5..14.5, y -13.0..13.0, 1.6 mm, holes at (+-12.35, +-10.85), as the mount (Pogo_ModuleMount_1x6_P2.54mm);
// - its top is taken by the stick (its outline, from the footprint's silkscreen, -10.0..8.25 by -11.75..10.0), and
//   by the pins' solder at x 9.6..12.4, |y| < 7.5: the frame stays outside those, but for the feet;
// - the case's opening, from the mount's courtyard (-14.6..14.6 by -13.1..13.1) grown by 1.5: -16.1..16.1 by
//   -14.6..14.6; the top layer 18..21 and the keyboard board's top at 8.0, over the case's bottom (ErgoCai Curved:
//   its joystick's plate as thick, its pogo seat's top 13 under the plate's);
// - ErgoCai Curved's pogo seat (ErgoCaiCurved.ts): screwed down through the mount's holes at (12.35, 10.85) and
//   (-12.35, -10.85) in this frame, M2 pan heads (ISO 7045 or ISO 14583: 4.0 round, 1.6 tall); its PA socket
//   (S06B-PASK-2) on its back under the mount, its six pins along y -7 at x -5..5, 1.8 mm out of the seat's top;
// - the pins' force, 6 x about 0.4 N at 3.8 mm, almost all on the feet at the pin end (x 12.35): taken there by
//   the pin end's hook;
// - PETG: the arms bend about 0.5 % (1.5 * t * deflection / length^2), far under its 3-4 %.
const fs = require('fs')
const path = require('path')
const {loadManifold, stl, glb, step} = require('../../../tools/mesh')
const {POGO, RIM_IN, RIM_OUT, ARM_SIDES, shapes, hookArms, basePlate, baseCuts} = require('../../../tools/pogo')

const arg = (name, value) => {
    const i = process.argv.indexOf(`--${name}`)
    return i > 0 ? process.argv[i + 1] : value
}
const SPACER_H = Number(arg('spacer', POGO.spacer.h))   // the board's bottom over the keyboard board's top
const CLAMP = Number(arg('clamp', POGO.clamp))          // the hooks, over the ledge
const OUT = arg('out', path.join(__dirname, 'retainer.stl'))
const BASE_OUT = arg('base-out', path.join(__dirname, 'base.stl'))
const STEP = arg('step', '')
const GLB = arg('glb', '')

// the pogo cartridge's sizes (tools/pogo.js, which cup.js --fix cartridge takes too)
const {board: BOARD, seated: SEATED, opening: OPENING, courtyard: COURTYARD, spacer: SPACER, seatHole: SEAT_HOLE,
       screw: SCREW, insert: INSERT, plate: PLATE, window: WINDOW, arm: ARM, hook: HOOK, lever: LEVER, slot: SLOT} = POGO
const HOLES = [[-12.35, -10.85], [-12.35, 10.85], [12.35, -10.85], [12.35, 10.85]]
const seated = ([x, y]) => SEATED.some(([sx, sy]) => sx === x && sy === y)
const SCREWED = HOLES.filter(hole => !seated(hole))   // the cartridge's own screws
const BOARD_TOP = POGO.keyboardTop + SPACER_H + BOARD.t
const LEDGE = POGO.ledge - BOARD_TOP             // the top layer's underside over the board's top
const CASE_TOP = POGO.caseTop - BOARD_TOP
const FOOT = {d: 4.0, h: 1.2}                    // a column from each foot up to the cover, the screw through it
// under the stick: as tall as the spacers, so the base prints flat on their tops (and the post's), and the board
// rests on it too
const POST = {d: 5.0, gap: 0}
const RIM = {...POGO.rim, z1: 2.0}               // z1: the corners that join the feet to the rim, their top
// the cover: its thickness, the cap's hole and its chamfer round the top, its gap to the case's opening, its
// posts' side, and the chamfer of its outer top edge
const COVER = {t: 1.2, hole: 13.0, dish: 0.4, clear: 0.3, post: 2.0, edge: 0.4}
const LEVER_ROOM = {around: 0.4, squeeze: 0.8}   // the levers' slots: round them, and inward for their travel
const SEGMENTS = POGO.segments

const main = async () => {
    const shape = shapes(await loadManifold(__dirname))
    const {Manifold, box, disc, rounded} = shape

    const holdTop = LEDGE + CLAMP                // the hooks' tops
    const parts = []

    // the rim: a wall round the board, from the board's bottom up to the cover. On the short sides the arms are
    // the wall: there it is open from the board's top to `SLOT` over the arm (they bend in, over the board), and up
    // to the cover over the lever's end of the arm (the lever comes up there, and bends in with it)
    const coverZ0 = CASE_TOP - COVER.t
    const rim = box(RIM_OUT.x0, RIM_OUT.x1, -RIM_OUT.y, RIM_OUT.y, RIM.z0, coverZ0 + 0.01)
        .subtract(box(RIM_IN.x0, RIM_IN.x1, -RIM_IN.y, RIM_IN.y, RIM.z0 - 1, coverZ0 + 1))
    const openings = ARM_SIDES.flatMap(({x0, x1}) => [
        box(x0 - 0.1, x1 + 0.1, ARM.free - SLOT, ARM.root - ARM.post, 0, holdTop + SLOT),
        box(x0 - 0.1, x1 + 0.1, ARM.free - SLOT, ARM.free + LEVER.length + SLOT, 0, coverZ0 + 1)])
    parts.push(rim.subtract(Manifold.union(openings)))

    // the feet, each a column up to the cover, and the corners that join them to the rim (outside the stick,
    // toward the board's corner)
    for (const [x, y] of HOLES) {
        parts.push(disc(FOOT.d, x, y, 0, coverZ0 + 0.01))
        const cx = x < 0 ? RIM_OUT.x0 : RIM_OUT.x1, cy = y < 0 ? -RIM_OUT.y : RIM_OUT.y
        parts.push(box(Math.min(x, cx), Math.max(x, cx), Math.min(y, cy), Math.max(y, cy), 0, RIM.z1))
    }

    // the hook arms: a post at the root (rim to the arm's top), the arm, the hook at the free end, its lever (the
    // hooks and the levers in tabs: they reach out of the rim)
    const arms = hookArms(shape, RIM.z0, holdTop, CASE_TOP)
    parts.push(...arms.parts)
    const tabs = arms.tabs

    // the cover: the top layer's opening less a little, round at the corners as it is, its top edge chamfered;
    // less the cap's hole with a chamfer round its top, the levers' slots and the screws' countersinks. On posts at
    // the rim's corners and the arms' roots, and on the corner columns
    const coverOut = COURTYARD.grown - COVER.clear
    let cover = Manifold.hull([rounded(coverOut, coverZ0, CASE_TOP - COVER.edge), rounded(coverOut - COVER.edge, CASE_TOP - COVER.edge, CASE_TOP)])
        .subtract(Manifold.cylinder(COVER.t + 2, COVER.hole, COVER.hole, 128).translate([0, 0, coverZ0 - 1]))
        .subtract(Manifold.cylinder(COVER.dish + 0.01, COVER.hole, COVER.hole + COVER.dish + 0.01, 128).translate([0, 0, CASE_TOP - COVER.dish]))
    for (const {out, x0, x1} of ARM_SIDES) {
        const sx0 = out > 0 ? x1 - LEVER.t - LEVER_ROOM.squeeze : x0 - LEVER_ROOM.around
        const sx1 = out > 0 ? x1 + LEVER_ROOM.around : x0 + LEVER.t + LEVER_ROOM.squeeze
        cover = cover.subtract(box(sx0, sx1, ARM.free - LEVER_ROOM.around, ARM.free + LEVER.length + LEVER_ROOM.around, coverZ0 - 1, CASE_TOP + 1))
        parts.push(box(x0, x1, ARM.root - ARM.post, ARM.root, holdTop - 0.01, coverZ0 + 0.01))
    }
    for (const x of [RIM_OUT.x0, RIM_OUT.x1 - COVER.post]) for (const y of [-RIM_OUT.y, RIM_OUT.y - COVER.post])
        parts.push(box(x, x + COVER.post, y, y + COVER.post, RIM.z0, coverZ0 + 0.01))
    // all but the cover, the hooks and the levers stays inside the rim, round at its corners like the opening
    const inside = Manifold.union(parts).intersect(rounded(COURTYARD.grown - (OPENING.y - RIM_OUT.y), RIM.z0 - 1, coverZ0 + 0.02))
    // the screws: clearance down the columns and the feet, a 90 degree countersink in the cover
    const sink = SCREW.head / 2 + 0.1
    const screwHoles = Manifold.union(SCREWED.flatMap(([x, y]) => [disc(SCREW.clear, x, y, -1, CASE_TOP + 1),
        Manifold.cylinder(sink - SCREW.clear / 2 + 0.01, SCREW.clear / 2, sink + 0.01, SEGMENTS).translate([x, -y, CASE_TOP - (sink - SCREW.clear / 2)])]))
    const frame = Manifold.union([inside, cover, ...tabs]).subtract(screwHoles)

    // a spacer, its bottom at z = 0: the spigot into the keyboard board's hole, the body under the module board,
    // the insert's hole in its top
    const reach = SCREW.length - CASE_TOP - BOARD.t       // the screw's reach into the insert
    if (reach > INSERT.length) throw new Error(`a ${SCREW.length} mm screw goes ${(reach - INSERT.length).toFixed(1)} mm past the insert`)
    if (INSERT.length + INSERT.extra > SPACER_H - 0.4) throw new Error('the insert is too long for the spacer')
    const spigot = Manifold.cylinder(SPACER.spigotH, SPACER.spigot / 2, SPACER.spigot / 2, SEGMENTS).translate([0, 0, -SPACER.spigotH])
    const lead = Manifold.cylinder(SPACER.chamfer, SPACER.spigot / 2 - SPACER.chamfer, SPACER.spigot / 2, SEGMENTS).translate([0, 0, -SPACER.spigotH - SPACER.chamfer])
    const spacer = Manifold.union([Manifold.cylinder(SPACER_H, SPACER.d / 2, SPACER.d / 2, SEGMENTS), spigot.translate([0, 0, SPACER.chamfer]), lead.translate([0, 0, SPACER.chamfer])])
        .subtract(Manifold.cylinder(INSERT.length + INSERT.extra + 0.01, INSERT.hole / 2, INSERT.hole / 2, SEGMENTS)
            .translate([0, 0, SPACER_H - INSERT.length - INSERT.extra]))
    // in place: under the board's holes, from the keyboard board's top (z = -BOARD.t - SPACER_H)
    const floor = -BOARD.t - SPACER_H
    // (over the seat's screws: wider, the pocket from below, no spigot, no insert)
    const seatSpacer = Manifold.cylinder(SPACER_H, SEAT_HOLE.d / 2, SEAT_HOLE.d / 2, SEGMENTS)
    const placed = ([x, y]) => (seated([x, y]) ? seatSpacer : spacer).translate([x, -y, floor])
    // the base: the spacers and the post on the plate
    const plate = basePlate(shape, floor)
    const post = Manifold.cylinder(SPACER_H - POST.gap, POST.d / 2, POST.d / 2, SEGMENTS).translate([0, 0, floor])
    // less the pockets over the seat's screw heads, up through the plate, and the window over its PA's pins
    const base = baseCuts(shape, Manifold.union([...HOLES.map(placed), post, plate]), floor)

    fs.writeFileSync(OUT, stl(frame, 'ErgoCai joystick retainer (manifold-3d)'))
    fs.writeFileSync(BASE_OUT, stl(base.translate([0, 0, -floor + SPACER.spigotH]), 'ErgoCai joystick retainer base (manifold-3d)'))
    const models = [{name: 'retainer', solid: frame, rgb: [0.93, 0.93, 0.95]}, {name: 'base', solid: base, rgb: [0.3, 0.55, 0.9]}]
    if (GLB) {
        fs.writeFileSync(GLB, glb(models, 'ErgoCai retainer.js (manifold-3d)'))
        console.log(`${GLB}: the frame and the base in place`)
    }
    if (STEP) {
        fs.writeFileSync(STEP, step(models, path.basename(STEP, path.extname(STEP)), 'retainer.js'))
        console.log(`${STEP}: the frame and the base in place`)
    }

    // what the hooks and the arms come to: how far each reaches under the ledge, and bends to pass it
    const under = [OPENING.x0 - (RIM_OUT.x0 - HOOK.reach), RIM_OUT.x1 + HOOK.reach - OPENING.x1]
    const length = ARM.root - ARM.post - (ARM.free + HOOK.length / 2)        // the root to the hook's middle
    const bend = Math.max(...under) + 0.05                                  // in past the top layer's edge
    const strain = 1.5 * RIM.wall * bend / length ** 2
    const b = frame.boundingBox()
    console.log(`${OUT}: ${(frame.volume() / 1000).toFixed(2)} cm3, ${frame.decompose().length} piece(s), ` +
                `x ${b.min[0].toFixed(2)}..${b.max[0].toFixed(2)} y ${b.min[1].toFixed(2)}..${b.max[1].toFixed(2)} ` +
                `z ${b.min[2].toFixed(2)}..${b.max[2].toFixed(2)}; the hooks ${under.map(u => u.toFixed(2)).join(' and ')} mm ` +
                `under the ledge (far end, pin end), ${CLAMP} mm over it; ` +
                `the arms bend ${bend.toFixed(2)} mm over ${length.toFixed(1)} mm (${(strain * 100).toFixed(2)} %)`)
    console.log(`${BASE_OUT}: ${(base.volume() / 1000).toFixed(2)} cm3, ${base.decompose().length} piece(s), the spacers ${SPACER_H} mm ` +
                `under the board, the post ${POST.gap} mm short of it, the plate ${PLATE.t} mm, open over the contact pads; ` +
                `the board's top at ${BOARD_TOP.toFixed(1)} over the case's bottom; ${SCREWED.length} screws M2 x ${SCREW.length} countersunk, ` +
                `${reach.toFixed(1)} mm into M2 x ${INSERT.length} x ${INSERT.hole} inserts; over the seat's screws at ` +
                `${SEATED.map(([x, y]) => `(${x}, ${y})`).join(' and ')}, ${SEAT_HOLE.d} mm spacers, ${SEAT_HOLE.pocket} x ` +
                `${SEAT_HOLE.depth} mm pockets, no spigots, no inserts; the plate open over ${Object.values(WINDOW).join(',')}`)
}

main().catch(e => { console.error(e); process.exit(1) })
