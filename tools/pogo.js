// The cartridge a module on the pogo mount (joystick/joystick-mount-pogo) is held in, as
// joystick/Alpsalpine-pogo/retainer/retainer.js makes it for the joystick and trackball/PMW3610-pogo/cup/cup.js
// --fix cartridge for the trackball: a printed frame round the module board, whose two hook arms snap under the case's
// top layer, and a printed base under the board, screwed together through two of the board's corner holes. The sizes
// both take (retainer.js's header says what they rest on), and the shapes both make of them. The frame of reference
// is the module board's, as KiCad places a footprint's 3D model: z up, the board's top at z = 0, x as the board's x
// and y as its -y (KiCad's y points down).
const POGO = {
    board: {x0: -14.5, x1: 14.5, y0: -13.0, y1: 13.0, t: 1.6},      // the module board
    // the two holes over ErgoCai Curved's seat's screws: no spigot, no insert, and the frame no screw there
    seated: [[12.35, 10.85], [-12.35, -10.85]],
    // the case: the keyboard board's top over the case's bottom, the top layer 18..21 (the ledge its underside) and
    // its opening; the mount's courtyard, which the case cuts round, grown
    keyboardTop: 8.0, ledge: 18.0, caseTop: 21.0,
    opening: {x0: -16.1, x1: 16.1, y: 14.6}, courtyard: {x0: -14.6, x1: 14.6, y: 13.1, grown: 1.5},
    clamp: 0.1,                                  // the hooks, over the ledge
    // a spacer, h the board's bottom over the keyboard board's top (the pins at 3.8 mm): 5.2 mm round, for the insert
    // in its top and 1 mm of wall round it; it reaches 0.45 mm past the board's edge, under the frame's rim, and keeps
    // 0.9 mm off the pins' bodies under the board (x 10..12, |y| < 7.35)
    spacer: {h: 3.8, d: 5.2, spigot: 2.15, spigotH: 1.2, chamfer: 0.2},
    // a spacer over a seat's screw (an M2 pan head, 4.0 round, 1.6 tall): 6 mm round, 0.8 mm of wall round a pocket
    // from its bottom 4.4 round and 1.7 deep; it keeps 0.52 mm off the pins' bodies and reaches 0.85 mm past the
    // board's edges, under the frame's rim
    seatHole: {d: 6.0, pocket: 4.4, depth: 1.7},
    // the screws that make the frame, the module board and the base one: M2 countersunk machine screws, 12 mm
    // overall, from the frame's top down through the board's holes into the inserts; their heads flush
    screw: {length: 12, clear: 2.3, head: 3.8},
    // M2 brass heat-set inserts, 3 mm long and 3.2 mm round (M2 x 3 x 3.2): their hole in the spacer's top, 0.2 mm
    // deeper than they are long, melted in with a soldering iron flush with the top before the board goes on
    insert: {length: 3.0, hole: 3.2, extra: 0.2},
    // the plate the spacers (and the retainer's post) stand on, on the keyboard board: the board's outline, round at
    // its corners, less the contact pads (x 9.6..12.4, |y| < 7.75) and a little round them
    plate: {t: 1.0, inset: 0.3, r: 2.15, pads: {x0: 9.4, x1: 12.6, y: 8.0}},
    // open, too, over the pins of ErgoCai Curved's seat's PA socket: 0.4 mm round their pads (1.2 x 1.75, x -5..5 at
    // y -7)
    window: {x0: -6, x1: 6, y0: -8.28, y1: -5.72},
    rim: {gap: 0.15, wall: 1.0, z0: -1.6},       // the frame's rim round the board: off it, thick, its bottom
    // the hook arms, one on each short side (the pin end, +x, and the far end): y from the root to the free end, the
    // arm's height, its root post; the hook: its length, how far it reaches out of the arm, its ramp, then its flat,
    // to its top; the lever at the free end, its length along the arm, its thickness (into the frame), and how far it
    // stands up past the case's top; the slot between the arm's free end and the rim; the levers' ribs, on their
    // outer faces, under the round top
    arm: {root: 9.0, free: -7.0, z0: 0.4, post: 1.5}, hook: {length: 4.0, reach: 1.0, ramp: 0.7, flat: 0.5},
    lever: {length: 4.0, t: 1.5, over: 1.5}, slot: 0.5, grip: {ribs: 2, rib: 0.2, pitch: 0.35, depth: 0.3},
    segments: 48,                                // round the discs and the levers' tops
}

// the rim's inside and outside, round the board; the hook arms' sides, in x from the rim's inside to its outside, and
// which way is out
const RIM_IN = {x0: POGO.board.x0 - POGO.rim.gap, x1: POGO.board.x1 + POGO.rim.gap, y: POGO.board.y1 + POGO.rim.gap}
const RIM_OUT = {x0: RIM_IN.x0 - POGO.rim.wall, x1: RIM_IN.x1 + POGO.rim.wall, y: RIM_IN.y + POGO.rim.wall}
const ARM_SIDES = [{out: -1, x0: RIM_OUT.x0, x1: RIM_IN.x0}, {out: 1, x0: RIM_IN.x1, x1: RIM_OUT.x1}]

// manifold-3d's classes, and the shapes made with them: a box and a disc from KiCad's coordinates (y down) to the
// model's (y up); the mount's courtyard grown by `by`, round at the corners as ergogen's expand makes the case's
// opening
const shapes = ({Manifold, CrossSection}) => {
    const C = POGO.courtyard
    return {
        Manifold, CrossSection,
        box: (x0, x1, y0, y1, z0, z1) => Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, -y1, z0]),
        disc: (d, x, y, z0, z1) => Manifold.cylinder(z1 - z0, d / 2, d / 2, POGO.segments).translate([x, -y, z0]),
        rounded: (by, z0, z1) => CrossSection.square([C.x1 - C.x0, 2 * C.y])
            .translate([C.x0, -C.y]).offset(by, 'Round', 2, 64).extrude(z1 - z0).translate([0, 0, z0]),
    }
}

// the hook arms, the frame's rim on the short sides: parts, a post at the root (rimZ0 up to the arm's top) and the
// arm; tabs (they reach out of the rim), the hook at the free end, flat on top and a ramp underneath, and the lever,
// thicker than the arm on its inside (over the board's edge, above it), a finger tab round on top with ribs on its
// outer face over the case's top (a rib that would reach the round top is an error). holdTop: the hooks' tops;
// caseTop: the case's top, over the board's
const hookArms = ({Manifold, box}, rimZ0, holdTop, caseTop) => {
    const {arm, hook, lever, grip} = POGO
    const parts = [], tabs = []
    for (const {out, x0, x1} of ARM_SIDES) {
        parts.push(box(x0, x1, arm.root - arm.post, arm.root, rimZ0, holdTop))
        parts.push(box(x0, x1, arm.free, arm.root, arm.z0, holdTop))
        // the hook: its section in x-z, swept along y
        const face = out > 0 ? x1 : x0, reach = out * hook.reach
        const z1 = holdTop, zFlat = z1 - hook.flat, z0 = zFlat - hook.ramp
        const hy0 = arm.free, hy1 = arm.free + hook.length
        const corners = [[face, z0], [face, z1], [face + reach, z1], [face + reach, zFlat]]
        tabs.push(Manifold.hull(corners.flatMap(([x, z]) => [[x, -hy0, z], [x, -hy1, z]])))
        const lx0 = out > 0 ? x1 - lever.t : x0, lx1 = out > 0 ? x1 : x0 + lever.t
        const r = lever.t / 2, top = caseTop + lever.over
        tabs.push(box(lx0, lx1, arm.free, arm.free + lever.length, arm.z0, top - r))
        tabs.push(Manifold.cylinder(lever.length, r, r, POGO.segments).rotate([90, 0, 0]).translate([(lx0 + lx1) / 2, -arm.free, top - r]))
        for (let k = 0; k < grip.ribs; k++) {
            const z = caseTop + 0.15 + grip.pitch * k
            if (z + grip.rib > top - r) throw new Error('a lever rib reaches its round top: fewer ribs, or a taller lever')
            tabs.push(box(out > 0 ? x1 : x0 - grip.depth, out > 0 ? x1 + grip.depth : x0, arm.free, arm.free + lever.length, z, z + grip.rib))
        }
    }
    return {parts, tabs}
}

// the base's plate, from floor (the keyboard board's top) up: the board's outline, round at its corners, less the
// contact pads and a little round them
const basePlate = ({CrossSection, box}, floor) => {
    const {board: B, plate: P} = POGO
    return CrossSection.square([B.x1 - B.x0 - 2 * P.inset - 2 * P.r, 2 * (B.y1 - P.inset - P.r)])
        .translate([B.x0 + P.inset + P.r, -(B.y1 - P.inset - P.r)]).offset(P.r, 'Round', 2, 64)
        .extrude(P.t).translate([0, 0, floor])
        .subtract(box(P.pads.x0, P.pads.x1, -P.pads.y, P.pads.y, floor - 1, floor + P.t + 1))
}

// the base less the pockets over the seat's screw heads, up through the plate, and the window over its PA's pins
const baseCuts = ({Manifold, box, disc}, base, floor) => {
    const {seated, seatHole: H, window: W, plate: P} = POGO
    return base.subtract(Manifold.union(seated.map(([x, y]) => disc(H.pocket, x, y, floor - 1, floor + H.depth))))
        .subtract(box(W.x0, W.x1, W.y0, W.y1, floor - 1, floor + P.t + 1))
}

module.exports = {POGO, RIM_IN, RIM_OUT, ARM_SIDES, shapes, hookArms, basePlate, baseCuts}
