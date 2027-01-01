// The side-read trackball's cartridge (trackball/PMW3610-side-pogo on the pogo mount, joystick/joystick-mount-pogo): a
// printed frame and a printed base, screwed together through the module board's two holes into one cartridge that
// snaps into the case (a case of its own: it opens round the mount's User.1 outline, cut: outline).
//
// - The base: a plate 1 mm thick on the keyboard board, the module board's outline, open over the mount's contact pads
//   (x -12.6..-9.4, |y| < 8); on it a spacer under each of the two holes, 3.8 mm (the pogo pins at 3.8 mm), a spigot
//   under each into the mount's hole, an M2 x 3 x 3.2 insert in each top. It prints upside down, on the spacers' tops.
// - The frame, one print: a rim round the module board's edge, from the board's bottom up to the cover; the ball's seat
//   on the board (a shell round the 20 mm ball, up to 2 mm under its equator, which stands 4 mm over the case's top, so
//   the thumb reaches the ball's side, as on keyball): three 2 mm support balls 30 degrees under the equator (at 0, 135
//   and 225 degrees: clear of the pogo pins at -x, under the lens) that the ball lies on, held by nothing over it;
//   two more level with its centre on each side of the lens (+-40 degrees), in posts up to the hood's top and roofed over to it, which stop
//   the thumb's push toward the sensor; open toward the lens; a slot the sensor board stands in, and a hood over its top, which stands 13.6 mm over the
//   case (in the case's top layer cut to the opening); a cover over it all flush with the case's top; a column on each
//   hole, an M2 x 12 countersunk screw down each into the base's inserts. It holds under the case's top layer at both
//   ends: a tongue at the +x end (behind the sensor board), which goes in first, the cartridge tilted, and a hook arm
//   at the thumb's end (-x, where the pins push up), which snaps as that end goes down. (No hook on a long side: the
//   25 mm ball's seat covers the +y edge, leaving its lever no room to be pressed, and overhangs the -y edge.)
//
// The frame of reference is the module board's (the mount's: the module goes on it as it is): x as the board's x, y as
// its -y (KiCad's y points down), z up, the board's top at z = 0, as KiCad places a footprint's 3D model.
//
// usage: node cartridge.js [--out <frame.stl>] [--base-out <base.stl>] [--glb <file.glb>] [--step <file.step>]
//   [--geometry <geometry.json>] [--way]
//   manifold-3d (MANIFOLD=<a node_modules folder that has it>); ERGOCAI_LIB for the mount's footprint
const fs = require('fs')
const path = require('path')
const {loadManifold, stl, glb, step} = require('../../../tools/mesh')
const arg = (name, value) => { const i = process.argv.indexOf(`--${name}`); return i > 0 ? process.argv[i + 1] : value }
const OUT = arg('out', path.join(__dirname, 'frame.stl'))
const BASE_OUT = arg('base-out', path.join(__dirname, 'base.stl'))
const GLB = arg('glb', ''), STEP = arg('step', '')

// the sizes that follow the ball's (build/geometry.py, from params.json): the module board's outline (KiCad's), the
// ball's size and centre, the sensor board's place, its lens and its body, the stops' height
const G = JSON.parse(fs.readFileSync(arg('geometry', path.join(__dirname, '..', 'build', 'geometry.json')), 'utf8'))
for (const w of G.warnings) console.log(`  note: ${w}`)
const OUTLINE = G.outline
const BOARD_T = 1.6
// the module board's two holes, at -x: a screw down each from the top (the +x end, behind the sensor board, has none:
// the tongue holds it, and the hood would stand over a hole there)
const HOLES = [[-12.35, -10.85], [-12.35, 10.85]]
const PADS = {x0: -12.6, x1: -9.4, y: 8.0}           // the mount's contact pads, and the pins' solder on the board's top
const AXIS = G.axis                                    // the ball's centre (KiCad y): its equator over the case's top
const BALL = G.ball, SUPPORT = 2, CLEAR = SUPPORT / 2  // the support balls stand out of the wall by half
const SENSOR = G.sensor
// the case (ErgoCai.ts): the keyboard board's top over the case's bottom, the spacers, the top layer 18..21
const KEYBOARD_TOP = 8.0, SPACER_H = 3.8
const BOARD_TOP = KEYBOARD_TOP + SPACER_H + BOARD_T    // 13.4
const LEDGE = 18.0 - BOARD_TOP, CASE_TOP = 21.0 - BOARD_TOP, CLAMP = 0.1
// the mount's outline (ErgoCaiLib Pogo_ModuleMount_1x6_P2.54mm, User.1: the side-read module's), which the case opens
// round grown by 1.5; as points in the model's frame (y up). It must hold the module board's outline (0.1 out) and
// the ball's seat where it passes the case's top layer (0.2 inside the case's opening): when it does not (a bigger
// ball), the outline that does goes to build/opening.json, for build/mount_outline.py to put into the mount, and the
// cartridge is made round it
const MOUNT = path.join(process.env.ERGOCAI_LIB || path.join(__dirname, '..', '..', '..', '..', 'ErgoCaiLib'),
                        'footprints', 'ErgoCai.pretty', 'Pogo_ModuleMount_1x6_P2.54mm.kicad_mod')
const OPENING = (() => {
    const poly = fs.readFileSync(MOUNT, 'utf8').split('(fp_poly').find(c => /\(layer "User\.1"\)/.test(c.split('(fp_')[0]))
    if (!poly) throw new Error(`${MOUNT}: no User.1 polygon, the side-read module's outline`)
    return [...poly.matchAll(/\(xy (-?[\d.]+) (-?[\d.]+)\)/g)].map(([, x, y]) => [Number(x), -Number(y)])
})()
const GROWN = 1.5
const RIM = {gap: 0.15, wall: 1.0, z0: -BOARD_T}
const COVER = {t: 1.2, clear: 0.3, edge: 0.4}
const SHELL = 1.0                                      // the seat's wall over the cavity
const TILT = 30, AZIMUTHS = [0, 135, 225]              // the support balls: under the equator, round the axis
const SEAT = SUPPORT - 0.05                            // their holes, a press fit
const RIM_UNDER = 2.0                                  // the seat's rim under the ball's equator: its side free for the thumb
// the stops: a 2 mm ball on each side of the lens, level with the ball's centre, in a post, that take the thumb's push
// toward the sensor (the ball is free over the equator on the other sides); over the lens's window a roof from the
// posts' tops to the hood, as wide as it, walled down to the case's top at its sides, which keeps light and dust off
// the lens and the header, open round the ball's axis wide enough for the ball to lift out
// All of it one height with the hood's top, one block. On the user's side (-y in the model, the board's +y), which the
// fingers reach, the wall only over the header (from `user` in front of the sensor board), the roof from there to that
// side's post
const STOP = {azimuths: [40, -40], d: 3.4, roof: 1.4, open: G.stop.open, user: 4.8}
// the visor over the ball from the case's top, a shell round it 0.8 mm off, between the sensor and the key matrix (+y
// in the model, the board's -y), where the fingers don't reach: the cap of the sphere toward azimuth 45, k its edge's
// distance from the centre (cos of its angle round), nothing toward the thumb (-x) or the user (-y). The ball goes in
// (and out) only by rising steeply over the seat's rim, toward the user's side and the thumb, and too big a visor
// closes that way: k 'auto' takes the biggest (k from 0.5 up by 0.05) that leaves it one (the search --way prints;
// 0.2 mm to spare); VISOR_K sets it, VISOR_AZ the azimuth
const VISOR = {azimuth: Number(process.env.VISOR_AZ || 45), k: process.env.VISOR_K ? Number(process.env.VISOR_K) : 'auto', gap: 0.8, t: 1.5}
// the ball's way into its seat (and out), searched toward each of `azimuths` (the open sides): its centre on a grid
// `step` apart in the upright plane that way, `along` steps out and `up` steps up at most, `spare` round the ball for
// the print; out when its centre is `beside` from the axis (a ball bigger than 20 mm: more by as much as its radius
// is), clear of the frame, and its bottom is over the case's top
const WAY = {azimuths: [180, -150, -135], step: 0.25, along: 80, up: 60, spare: 0.2, beside: 14}
// the lens's retainer, the base plate a mouse has under it (LM18-LSI datasheet, figure 2): the lens hangs on its two
// posts in the sensor, nothing else holds it toward the ball, and its reference plane must stay 2.4 mm from the ball.
// A strip on each of its long edges (its body 8.25 mm across, the optical centre on its middle line) presses its
// reference plane back against the sensor, `lip` of it, `t` thick, `half` each way along it from the optical centre
// (inside the 12.90 mm body whichever end the centre is nearer, 3.70 + 1.3 or the rest); down to the module board
// and up to the roof. The optics between the strips stay open
const LENS = {across: 8.25, lip: 1.0, t: 1.0, half: 4.5}
// the edges a hand meets, rounded (not those toward the ball): the hood's block (the hood, the roof over the lens, its
// walls, the posts), as one:
// its corners seen from above `plan` round, the edge of its top `top`; the seat's rim a half-round bead; the hooks'
// levers over the case's top `lever` round
const ROUND = {plan: 2.0, top: 2.5, lever: 0.5}
const SLOT = {gap: 0.2}                                // round the sensor board in the frame
// the hood round the sensor board's back and over its top (wall, over); side: the roof's walls, thicker inward
const HOOD = {wall: 1.6, over: 1.6, side: 2.4}
const FOOT = {d: 4.0}
const SCREW = {length: 12, clear: 2.3, head: 3.8}
const SPACER = {d: 5.2, spigot: 2.15, spigotH: 1.2, chamfer: 0.2}
const INSERT = {length: 3.0, hole: 3.2, extra: 0.2}
const PLATE = {t: 1.0, inset: 0.3}
// the hook arm: the thumb's end (-x, along y): from the root to the free end, the arm's
// height and root post; the hook; the lever at the free end
const ARM = {root: -8.0, free: 8.0, z0: 0.4, post: 1.5}, HOOK = {length: 4.0, reach: 1.0, ramp: 0.7, flat: 0.5}
const LEVER = {length: 4.0, t: 1.5, over: 1.5}, GAP = 0.5, BEND = 1.2
// the arm's outside face, the rim's (the board's outline out by the rim's gap and wall), and the rim's inside there;
// the way along y from its root to its free end
const ARM_FACE = OUTLINE.reduce((m, [x]) => Math.min(m, x), 0) - RIM.gap - RIM.wall, ARM_IN = ARM_FACE + RIM.wall
const ARM_WAY = Math.sign(ARM.free - ARM.root)
// the tongue at the +x end: from the rim's face to `under` past the case's opening under its top layer, `half` each
// way along y, `t` thick, its top on the layer's underside, the lower outer edge chamfered; the cover over it `clear`
// back from the opening's edge (0.3 elsewhere), so the cartridge tilts on the tongue going in (15 degrees or so)
const TONGUE = {under: 1.0, half: 3.0, t: 1.2, chamfer: 0.5, clear: 0.8}
const SEGMENTS = 64

// the ball's radius and centre (the model's frame, y up), its cavity's radius, the seat's shell's outside and the
// seat's flat top
const R = BALL / 2, C = [AXIS.x, -AXIS.y, AXIS.z], CAVITY_R = R + CLEAR, SHELL_R = CAVITY_R + SHELL
const SEAT_TOP = AXIS.z - RIM_UNDER
// the hooks' tops, under the case's top layer; the cover's underside, and its edge out from the opening
const HOLD_TOP = LEDGE + CLAMP, COVER_Z0 = CASE_TOP - COVER.t, COVER_OUT = GROWN - COVER.clear
// the hood's sides (HOOD_M the matrix's, the board's -y, at y = -HOOD_M; HOOD_U the user's), the sensor board's ends
// that far out; its front toward the ball, and its top: the stops' block's
const HOOD_M = -SENSOR.y0 + SLOT.gap + HOOD.wall, HOOD_U = SENSOR.y1 + SLOT.gap + HOOD.wall
const HOOD_FRONT = SENSOR.x0 - SLOT.gap - HOOD.wall, HOOD_TOP = SENSOR.top + SLOT.gap + HOOD.over
// the roof: on the matrix's side (the board's -y) from the ball's axis, over the lens's window, to Y_SPLIT; on the
// user's side only over the header, from USER_X
const Y_SPLIT = SENSOR.lens.y1 + 0.5, USER_X = SENSOR.x0 - STOP.user
// the matrix's side's wall, and the roof over it, start where the ball's cavity leaves the wall 1.2 mm: nearer the
// axis the cavity hollows the wall to a thin skin (the 25 mm ball's cavity reaches past the wall's face)
const WALL_M = AXIS.x + Math.sqrt(Math.max(0, (CAVITY_R + 1.2) ** 2 - (HOOD_M + AXIS.y) ** 2))
// the opening round the ball, through the roof and the user's side's block: no nearer than the ball's cavity
const OPEN_R = Math.max(STOP.open, CAVITY_R)
// the base's underside, on the keyboard board; the screws' length in the inserts
const FLOOR = -BOARD_T - SPACER_H, SCREW_REACH = SCREW.length - CASE_TOP - BOARD_T

// the points counterclockwise, as a cross-section takes an outline
const ccw = pts => pts.reduce((s, [x, y], i) => { const [u, v] = pts[(i + 1) % pts.length]; return s + x * v - u * y }, 0) > 0 ? pts : [...pts].reverse()

// manifold-3d's classes, and the shapes the steps make of them (boxes, discs, the board's outline) from KiCad's
// coordinates, y down, in the model's
const shapes = ({Manifold, CrossSection}) => {
    const box = (x0, x1, y0, y1, z0, z1) => Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, -y1, z0])   // KiCad y
    // a box with every edge r round: the hull of a ball in each corner
    const rbox = (x0, x1, y0, y1, z0, z1, r) => Manifold.hull([x0 + r, x1 - r].flatMap(x => [y0 + r, y1 - r].flatMap(y => [z0 + r, z1 - r]
        .map(z => Manifold.sphere(r, 16).translate([x, -y, z])))))
    const disc = (d, x, y, z0, z1) => Manifold.cylinder(z1 - z0, d / 2, d / 2, 48).translate([x, -y, z0])
    const board = new CrossSection([ccw(OUTLINE.map(([x, y]) => [x, -y]))])
    const grown = (cs, by, z0, z1) => cs.offset(by, 'Round', 2, 64).extrude(z1 - z0).translate([0, 0, z0])
    // the ball's cavity; the window from it toward the lens: the lens's box, a little round it, out from the cavity
    const cavity = () => Manifold.sphere(CAVITY_R, SEGMENTS * 2).translate(C)
    const L = SENSOR.lens
    const lensWindow = () => box(AXIS.x + R - 1, SENSOR.x0 + 0.01, L.y0 - 0.5, L.y1 + 0.5, L.z0 - 0.8, L.z1 + 0.8)
    // on the hook arm: x from its face to the rim's inside, d more each way; y from a to b (either way round)
    const alongArm = (a, b, z0, z1, d = 0) => box(ARM_FACE - d, ARM_IN + d, Math.min(a, b), Math.max(a, b), z0, z1)
    return {Manifold, CrossSection, box, rbox, disc, board, grown, cavity, lensWindow, alongArm}
}

// the case's opening: the mount's, or one that holds the board and the seat
const caseOpening = ({CrossSection, board}) => {
    const seatR = Math.sqrt(SHELL_R ** 2 - Math.max(0, AXIS.z - CASE_TOP) ** 2)
    const needed = CrossSection.union([board.offset(0.1, 'Miter', 2),
                                       CrossSection.circle(seatR + 0.2 - GROWN, 96).translate([C[0], C[1]])])
    let opening = new CrossSection([ccw(OPENING)])
    // (and when the mount's is bigger than it needs: the case's opening no wider than the module)
    if (needed.subtract(opening).area() > 0.05 || opening.subtract(needed).area() > 0.05) {
        opening = needed.simplify(0.01)
        const pts = opening.toPolygons()[0].map(([x, y]) => [Number(x.toFixed(3)), Number((-y).toFixed(3))])
        fs.writeFileSync(path.join(__dirname, '..', 'build', 'opening.json'), JSON.stringify({user1: pts}, null, 1))
        console.log(`  note: the mount's User.1 does not fit this module (the seat ${seatR.toFixed(2)} round at the case's top): ` +
                    `the outline that fits is in build/opening.json; run build/mount_outline.py to put it into the mount`)
    }
    return opening
}

// the frame's body: the rim, the cover, the columns, the seat and the hood, less the ball's cavity and the support
// balls' seats, the lens's window, the rooms for the sensor board, the pins and the screws, and the hook arm's
const body = ({Manifold, box, disc, board, grown, cavity, lensWindow, alongArm}, opening) => {
    const parts = [], cuts = []
    // the rim round the board, the board's bottom to the cover; the cover over the opening, its edge in steps
    parts.push(grown(board, RIM.gap + RIM.wall, RIM.z0, COVER_Z0 + 0.01).subtract(grown(board, RIM.gap, RIM.z0 - 1, COVER_Z0 + 1)))
    const steps = 4
    parts.push(grown(opening, COVER_OUT, COVER_Z0, CASE_TOP - COVER.edge))
    for (let k = 0; k < steps; k++)
        parts.push(grown(opening, COVER_OUT - COVER.edge * (k + 1) / steps, CASE_TOP - COVER.edge + COVER.edge * k / steps - 0.001, CASE_TOP - COVER.edge + COVER.edge * (k + 1) / steps))
    // the columns on the holes, the board's top to the cover
    for (const [x, y] of HOLES) parts.push(disc(FOOT.d, x, y, 0, COVER_Z0 + 0.01))
    // the seat: a shell round the ball on the board (its cavity cut below), up to RIM_UNDER under the equator; the ball
    // lies in it on the support balls, held by nothing over it (as keyball's): it lifts out
    parts.push(Manifold.sphere(SHELL_R, SEGMENTS * 2).translate(C).intersect(Manifold.cube([60, 60, SEAT_TOP]).translate([-30 + C[0], -30 + C[1], 0])))
    // the hood over the sensor board: round its back and over its top, open toward the ball (the lens looks out)
    const hood = box(HOOD_FRONT, SENSOR.body.x1 + SLOT.gap + HOOD.wall, -HOOD_M, HOOD_U, COVER_Z0, HOOD_TOP)
    // in the case's top layer no wider than the cover, so it goes through the opening (thinner at the +y corner, which
    // the outline cuts back); over the case's top all of it
    const hoodIn = grown(opening, COVER_OUT, COVER_Z0 - 1, CASE_TOP)
    parts.push(hood.intersect(hoodIn), hood.intersect(box(-50, 50, -50, 50, CASE_TOP - 0.001, CASE_TOP + 50)))
    // the cavity, the support balls' seats, the window toward the lens
    cuts.push(cavity())
    // each support ball's seat: a hole along the line to the ball's centre, from inside the cavity out to where the
    // support ball, touching the ball, has its far side (as cup.js; OFF degrees off the ball's bottom)
    const OFF = 90 - TILT
    for (const a of AZIMUTHS) {
        const start = R - 0.5, reach = R + SUPPORT
        cuts.push(Manifold.cylinder(reach - start, SEAT / 2, SEAT / 2, 32).rotate([0, 180 - OFF, 0])
            .translate([start * Math.sin(OFF * Math.PI / 180), 0, -start * Math.cos(OFF * Math.PI / 180)]).rotate([0, 0, a]).translate(C))
    }
    cuts.push(lensWindow())
    // the sensor board's slot (it stands on the module board), its parts and the header room behind it
    cuts.push(box(SENSOR.x0 - SLOT.gap, SENSOR.x1 + SLOT.gap, SENSOR.y0 - SLOT.gap, SENSOR.y1 + SLOT.gap, -0.01, SENSOR.top + SLOT.gap))
    cuts.push(box(SENSOR.x1, SENSOR.body.x1 + SLOT.gap, SENSOR.y0 - SLOT.gap, SENSOR.y1 + SLOT.gap, 0, SENSOR.top + SLOT.gap))   // its back, the sensor and parts
    // the pins' solder on the board's top, the screws' clearance and countersinks
    cuts.push(box(PADS.x0, PADS.x1, -PADS.y, PADS.y, -0.1, 1.0))
    const sink = SCREW.head / 2 + 0.1
    for (const [x, y] of HOLES) {
        cuts.push(disc(SCREW.clear, x, y, -1, CASE_TOP + 1))
        cuts.push(Manifold.cylinder(sink - SCREW.clear / 2 + 0.01, SCREW.clear / 2, sink + 0.01, 48).translate([x, -y, CASE_TOP - (sink - SCREW.clear / 2)]))
    }
    // the hook arm, the rim open over it: from past its root post to past its free end, and over its lever
    cuts.push(alongArm(ARM.root + ARM_WAY * ARM.post, ARM.free + ARM_WAY * GAP, 0, HOLD_TOP + GAP, 0.1),
              alongArm(ARM.free - ARM_WAY * LEVER.length, ARM.free + ARM_WAY * GAP, 0, COVER_Z0 + 1, 0.1))
    return Manifold.union(parts).subtract(Manifold.union(cuts))
}

// the stops (after the window's cut, which they stand in): the posts on the board, carved by the ball's cavity, each
// ball's hole along the line to the ball's centre, from inside the cavity; and the roof, the user's side's block and
// the walls, one block with them
const stopBlock = ({Manifold, box, cavity}) => {
    const posts = {}
    const solids = [], holes = []
    for (const a of STOP.azimuths) {
        const c = Math.cos(a * Math.PI / 180), s = Math.sin(a * Math.PI / 180), rp = CAVITY_R + STOP.d / 2 - 0.3
        const [px, py] = [C[0] + rp * c, C[1] + rp * s]
        posts[a] = [px, py]
        // (the user's side's post only up to the case's top: over it the solid block there holds that ball)
        solids.push(Manifold.cylinder(a < 0 ? CASE_TOP + 0.01 : HOOD_TOP, STOP.d / 2, STOP.d / 2, 32).translate([px, py, 0]))
        const start = R - 0.5, reach = R + SUPPORT
        holes.push(Manifold.cylinder(reach - start, SEAT / 2, SEAT / 2, 32).rotate([0, 90, 0]).translate([start, 0, 0]).rotate([0, 0, a]).translate(C))
    }
    const [ux] = posts[Math.min(...STOP.azimuths)]              // the user's side's post (model y up)
    const ballOpening = () => Manifold.cylinder(HOOD_TOP + 1, OPEN_R, OPEN_R, 96).translate([C[0], C[1], 0])
    // the roof
    solids.push(Manifold.union([box(WALL_M, HOOD_FRONT + 0.5, -HOOD_M, Y_SPLIT, HOOD_TOP - STOP.roof, HOOD_TOP),
                                box(USER_X, HOOD_FRONT + 0.5, Y_SPLIT - 0.01, HOOD_U, HOOD_TOP - STOP.roof, HOOD_TOP)])
        .subtract(ballOpening()))
    // on the user's side, from that side's post back to the hood, solid over the case's top (beside the lens, over the
    // header), so the post joins the block with no thin roof over nothing
    // (out to where the post's outside was: one block, the ball's hole in its face toward the ball, no half post standing
    // out of it; the post is all on that side of the lens's window)
    // (its face toward the ball the roof's opening, an upright cylinder no nearer the axis than the cavity: the cavity's
    // sphere alone cut its corner to a knife edge, up its whole height)
    solids.push(box(ux - STOP.d / 2, HOOD_FRONT + 0.5, Y_SPLIT - 0.01, HOOD_U, CASE_TOP - 0.001, HOOD_TOP).subtract(ballOpening()))
    // and a wall down each side of it to the case's top, so no light comes in from the sides either
    // (on the matrix's side the thick part stops short of the lens, which reaches to that side's edge)
    solids.push(box(WALL_M, SENSOR.lens.x0 - SLOT.gap, -HOOD_M, -HOOD_M + HOOD.side, CASE_TOP - 0.001, HOOD_TOP))
    solids.push(box(WALL_M, HOOD_FRONT + 0.5, -HOOD_M, -HOOD_M + HOOD.wall, CASE_TOP - 0.001, HOOD_TOP))
    solids.push(box(USER_X, HOOD_FRONT + 0.5, HOOD_U - HOOD.side, HOOD_U, CASE_TOP - 0.001, HOOD_TOP))
    // and across the user's side's end of it, down to the case's top
    solids.push(box(USER_X, USER_X + HOOD.side, Y_SPLIT - 0.01, HOOD_U, CASE_TOP - 0.001, HOOD_TOP))
    return Manifold.union(solids).subtract(cavity()).subtract(Manifold.union(holes))
}

// the visor: the shell, cut to its cap and to over the case's top, clear of the lens's window
const visor = ({Manifold, box, lensWindow}, k) => {
    const vIn = R + VISOR.gap, vOut = vIn + VISOR.t
    return Manifold.sphere(vOut, SEGMENTS * 2).subtract(Manifold.sphere(vIn, SEGMENTS * 2)).translate(C)
        .intersect(Manifold.cube([100, 100, 100]).translate([k * vIn, -50, -50]).rotate([0, 0, VISOR.azimuth]).translate(C))
        .intersect(box(-50, 50, -50, 50, CASE_TOP, HOOD_TOP))     // no higher than the hood's block: one height
        .subtract(lensWindow())
}

// the lens's retainer: the two strips on its reference plane, down to the board and up to the roof
// (the lower strip held also by a bar over the case's top to the matrix's side's wall)
const lensRetainer = ({Manifold, box, cavity}) => {
    const lx1 = SENSOR.lens.x0, lx0 = lx1 - LENS.t, ly0 = AXIS.y - LENS.half, ly1 = AXIS.y + LENS.half
    const zLow = AXIS.z - LENS.across / 2, zHigh = AXIS.z + LENS.across / 2
    return Manifold.union([box(lx0, lx1, ly0, ly1, 0, zLow + LENS.lip), box(lx0, lx1, ly0, ly1, zHigh - LENS.lip, HOOD_TOP),
                           box(lx0, lx1, -HOOD_M, ly0 + 0.01, CASE_TOP, zLow + LENS.lip)])
        .subtract(cavity())
}

// the hook arm: the root post, the arm, the hook (its section across the arm, swept along it), the lever at the free
// end, up through the cover; and what the frame loses for it: its room in the cover, and the seat's and the frame's
// clear of the arm bending in
const hookArm = ({Manifold, box, rbox, alongArm}) => {
    const post = alongArm(ARM.root, ARM.root + ARM_WAY * ARM.post, RIM.z0, COVER_Z0 + 0.01)
    const arm = alongArm(ARM.root, ARM.free, ARM.z0, HOLD_TOP)
    const h0 = Math.min(ARM.free, ARM.free - ARM_WAY * HOOK.length), h1 = Math.max(ARM.free, ARM.free - ARM_WAY * HOOK.length)
    const zf = HOLD_TOP - HOOK.flat, z0 = zf - HOOK.ramp
    const across = [[ARM_FACE, z0], [ARM_FACE, HOLD_TOP], [ARM_FACE - HOOK.reach, HOLD_TOP], [ARM_FACE - HOOK.reach, zf]]
    const hook = Manifold.hull(across.flatMap(([c, z]) => [[c, -h0, z], [c, -h1, z]]))
    const l0 = Math.min(ARM.free, ARM.free - ARM_WAY * LEVER.length), l1 = Math.max(ARM.free, ARM.free - ARM_WAY * LEVER.length)
    const lever = rbox(ARM_FACE, ARM_FACE + LEVER.t, l0, l1, ARM.z0, CASE_TOP + LEVER.over, ROUND.lever)
    const room = box(ARM_FACE - 0.5, ARM_IN + LEVER.t + BEND, l0 - 0.4, l1 + 0.4, COVER_Z0 - 1, CASE_TOP + 1)
    const bend = box(ARM_IN, ARM_IN + BEND, Math.min(ARM.root, ARM.free) - GAP, Math.max(ARM.root, ARM.free) + GAP, -0.1, HOLD_TOP + GAP)
    return {pieces: [post, arm, hook, lever], room, bend}
}

// the tongue at the +x end; and what the frame loses for it: the cover there back from the opening's edge
const tongue = ({Manifold, box}, opening) => {
    const face = OUTLINE.reduce((m, [x]) => Math.max(m, x), 0) + RIM.gap + RIM.wall, edge = opening.bounds().max[0] + GROWN
    const tip = edge + TONGUE.under, z1 = LEDGE, z0 = LEDGE - TONGUE.t
    const across = [[face - 0.01, z0], [face - 0.01, z1], [tip, z1], [tip, z0 + TONGUE.chamfer], [tip - TONGUE.chamfer, z0]]
    return {piece: Manifold.hull(across.flatMap(([x, z]) => [[x, -TONGUE.half, z], [x, TONGUE.half, z]])),
            cut: box(edge - TONGUE.clear, 100, -50, 50, COVER_Z0 - 0.01, CASE_TOP + 0.01)}
}

// the hood's block rounded: its outline at the top (everything that reaches HOOD_TOP), its convex corners ROUND.plan
// round and its top's edge ROUND.top round, as an envelope; what of the block's prism lies outside it, the skin the
// frame loses. Only that skin: the rooms inside, and what stands outside the outline (the visor, the seat), stay
const roundedSkin = ({Manifold, CrossSection}, frame) => {
    // the outline rounded is the block's with the room round the ball filled in (between the walls, from where they
    // start): so the roof's edge round the ball, which no hand reaches, is no edge of it and stays sharp
    const P = frame.slice(HOOD_TOP - 0.05)
    const ballRoom = CrossSection.circle(OPEN_R + 0.05, 96).translate([C[0], C[1]])
        .intersect(CrossSection.square([HOOD_FRONT + 0.5 - AXIS.x, HOOD_M + HOOD_U - 2 * HOOD.side]).translate([AXIS.x, -(HOOD_U - HOOD.side)]))
    // (0.01 out, so its straight sides do not lie on the walls' faces, which left faces of no thickness there)
    const Pr = P.add(ballRoom).offset(-ROUND.plan, 'Round', 2, 32).offset(ROUND.plan + 0.01, 'Round', 2, 32)
    const r = ROUND.top, bands = 16, layers = [Pr.extrude(HOOD_TOP - r - CASE_TOP + 0.01).translate([0, 0, CASE_TOP - 0.01])]
    for (let k = 0; k < bands; k++) {
        const z0 = HOOD_TOP - r + r * k / bands, z1 = HOOD_TOP - r + r * (k + 1) / bands, dz = (z0 + z1) / 2 - (HOOD_TOP - r)
        layers.push(Pr.offset(-(r - Math.sqrt(r * r - dz * dz)), 'Round', 2, 32).extrude(z1 - z0 + 0.001).translate([0, 0, z0]))
    }
    // (the prism 0.05 out past the outline's outsides, its rooms as they are: on the outline itself the cut left
    // sheets of no thickness standing on the block's faces, which a renderer draws as stray triangles)
    const area = p => p.reduce((s, q, i) => s + q[0] * p[(i + 1) % p.length][1] - p[(i + 1) % p.length][0] * q[1], 0)
    const outside = new CrossSection(P.toPolygons().filter(p => area(p) > 0))
    return P.add(outside.offset(0.05, 'Miter').subtract(outside)).extrude(HOOD_TOP + 1 - CASE_TOP).translate([0, 0, CASE_TOP])
        .subtract(Manifold.union(layers))
}

// the seat's rim: a half-round bead on its flat top, clear of the cavity and the lens's window
const rimBead = ({CrossSection, cavity, lensWindow}) => {
    const dz = AXIS.z - SEAT_TOP
    const rin = Math.sqrt(CAVITY_R ** 2 - dz * dz), rout = Math.sqrt(SHELL_R ** 2 - dz * dz)
    const ring = CrossSection.circle((rout - rin) / 2, 24).translate([(rin + rout) / 2, 0]).revolve(96).translate([C[0], C[1], SEAT_TOP])
    return ring.subtract(cavity()).subtract(lensWindow())
}

// the ball's way into its seat (and out), a search on WAY's grid: by azimuth, the way or null
const ballWays = ({Manifold, box}, solid) => {
    const near = solid.intersect(box(C[0] - 30, C[0] + 30, AXIS.y - 30, AXIS.y + 30, 0, 50))
    const hits = (x, y, z) => near.intersect(Manifold.sphere(R + WAY.spare, 40).translate([x, y, z])).volume() > 0.01
    const found = {}
    for (const az of WAY.azimuths) {
        const [dx, dy] = [Math.cos(az * Math.PI / 180), Math.sin(az * Math.PI / 180)]
        const seen = new Map(), queue = [[0, 0]]; seen.set('0,0', null); let out = null
        while (queue.length && !out) {
            const [i, j] = queue.shift()
            for (const [di, dj] of [[1, 0], [0, 1], [-1, 0], [0, -1], [1, 1], [-1, 1]]) {
                const a = i + di, b = j + dj, key = `${a},${b}`
                if (a < 0 || b < 0 || a > WAY.along || b > WAY.up || seen.has(key)) continue
                seen.set(key, `${i},${j}`)
                if (hits(C[0] + a * WAY.step * dx, C[1] + a * WAY.step * dy, C[2] + b * WAY.step)) continue
                // out: beside the frame, over the case's top
                if (a * WAY.step >= WAY.beside + R - 10 && C[2] + b * WAY.step - R >= CASE_TOP) { out = key; break }
                queue.push([a, b])
            }
        }
        let way = [], k = out
        while (k) { way.unshift(k.split(',').map(v => Number(v) * WAY.step)); k = seen.get(k) }
        found[az] = out ? way : null
    }
    return found
}

// the visor's k: VISOR.k, or for 'auto' the biggest visor that leaves the ball a way in (null: none does)
const visorK = (shape, frame) => {
    if (VISOR.k !== 'auto') return VISOR.k
    const open = w => Object.values(w).some(p => p)
    let best = null
    for (let k = 0.5; k <= 0.951; k += 0.05)
        if (open(ballWays(shape, frame.add(visor(shape, k))))) { best = Number(k.toFixed(2)); break }
    console.log(best === null ? '  note: no visor leaves the ball a way in: none' :
                `  the visor: ${(Math.acos(best) * 180 / Math.PI).toFixed(0)} degrees round (k ${best}), the biggest that leaves the ball a way in`)
    return best
}

// the frame's last cuts
const trimmed = ({Manifold, box}, frame, skin) => {
    // on the matrix's side, where the roof's wall is, nothing over the case's top beyond the wall's face: the
    // seat's bowl and the visor are rounder than the wall is far out, and stood out of it in a thin crescent
    frame = frame.subtract(box(WALL_M, 100, -100, -HOOD_M - 0.01, CASE_TOP, 50))
    // and the block's rounded skin off again, the visor's edge in it too
    frame = frame.subtract(skin)
    // and the walls' faces 0.002 mm in: the booleans on them left sheets of no thickness standing in their planes
    frame = frame.subtract(Manifold.union([box(WALL_M, 100, -100, -HOOD_M + 0.002, CASE_TOP, 50), box(USER_X, 100, HOOD_U - 0.002, 100, CASE_TOP, 50)]))
    // points closer than 0.001 mm merged: the booleans round the posts leave edges of no length
    frame = frame.simplify(0.001)
    // slivers the booleans leave (no volume) out
    const solids = frame.decompose()
    return solids.length > 1 ? Manifold.union(solids.filter(p => p.volume() > 0.01)) : frame
}

// what the frame must keep clear of, checked: the ball (and 0.3 round it), the sensor board, its lens and its body,
// the header in front of it (body and pins), the pogo pins' solder; with --way, the ball's way out; the hood's top
const check = (shape, frame) => {
    const {Manifold, CrossSection, box} = shape
    const keepClear = {
        ball: Manifold.sphere(R + 0.3, 96).translate(C),
        'sensor board': box(SENSOR.x0, SENSOR.x1, SENSOR.y0, SENSOR.y1, -BOARD_T, SENSOR.top),
        lens: box(SENSOR.lens.x0, SENSOR.x0, SENSOR.lens.y0, SENSOR.lens.y1, SENSOR.lens.z0, SENSOR.lens.z1),
        'sensor body': box(SENSOR.x1, SENSOR.body.x1, SENSOR.body.y0, SENSOR.body.y1, SENSOR.body.z0, SENSOR.body.z1),
        header: box(SENSOR.x0 - 3.81 - 0.8, SENSOR.x0, 5.3, 13.0, -0.01, 6.0),
        'pins solder': box(PADS.x0, PADS.x1, -PADS.y, PADS.y, 0, 0.8),
        // what the sensor sees of the ball and the light to it: the lens's face to the ball, 3 mm round its axis
        'optical path': box(AXIS.x + R - 1, SENSOR.lens.x0, AXIS.y - 3, AXIS.y + 3, AXIS.z - 3, AXIS.z + 3).subtract(Manifold.sphere(R, 72).translate(C)),
    }
    if (process.argv.includes('--way'))
        for (const [az, way] of Object.entries(ballWays(shape, frame)))
            console.log(`  the ball's way out toward azimuth ${az}: ${way ? way.filter((p, i) => i % 4 === 0 || i === way.length - 1).map(([a, b]) => `(${a}, +${b})`).join(' ') : 'none'}`)
    const zc = SENSOR.top + SLOT.gap + 0.3, room = CrossSection.square([SENSOR.body.x1 + SLOT.gap - (SENSOR.x0 - SLOT.gap), SENSOR.y1 - SENSOR.y0 + 2 * SLOT.gap])
        .translate([SENSOR.x0 - SLOT.gap, -(SENSOR.y1 + SLOT.gap)])
    const openArea = room.subtract(frame.slice(zc)).area()
    if (openArea > 0.01) console.log(`  the hood's top is open over the rooms inside it: ${openArea.toFixed(2)} mm2`)
    for (const [name, solid] of Object.entries(keepClear)) {
        const v = frame.intersect(solid).volume()
        if (v > 0.01) console.log(`  the frame meets the ${name}: ${v.toFixed(2)} mm3`)
    }
}

// the base: the plate on the keyboard board (open over the pads), the spacers with spigots and inserts
const baseOf = ({Manifold, box, disc, board, grown}) => {
    // (open under the header's pins too, which come through the module board: cut 1 mm under it, their solder clear)
    const HD = G.header
    let base = grown(board, -PLATE.inset, FLOOR, FLOOR + PLATE.t).subtract(box(PADS.x0, PADS.x1, -PADS.y, PADS.y, FLOOR - 1, FLOOR + PLATE.t + 1))
        .subtract(box(HD.x - 1.2, HD.x + 1.2, HD.y1 - 1.2, HD.y1 + 5 * HD.pitch + 1.2, FLOOR - 1, FLOOR + PLATE.t + 1))
    for (const [x, y] of HOLES) {
        base = base.add(disc(SPACER.d, x, y, FLOOR, FLOOR + SPACER_H))
            .add(disc(SPACER.spigot, x, y, FLOOR - SPACER.spigotH, FLOOR + 0.01))
            .add(Manifold.cylinder(SPACER.chamfer, SPACER.spigot / 2 - SPACER.chamfer, SPACER.spigot / 2, 48).translate([x, -y, FLOOR - SPACER.spigotH - SPACER.chamfer]))
            .subtract(disc(INSERT.hole, x, y, FLOOR + SPACER_H - INSERT.length - INSERT.extra, FLOOR + SPACER_H + 0.01))
    }
    if (SCREW_REACH > INSERT.length) throw new Error(`the screws reach ${(SCREW_REACH - INSERT.length).toFixed(1)} mm past their inserts`)
    return base
}

// the files: the frame, the base (on its spigots' tips), and the two with the ball and the small balls in the glTF and
// the STEP; what they are, printed
const write = ({Manifold}, frame, base) => {
    const ballSolid = Manifold.sphere(R, 72).translate(C)
    // the small balls: the supports under the equator, the stops level with the ball's centre
    const d = R + SUPPORT / 2, t = TILT * Math.PI / 180
    const supports = AZIMUTHS.map(a => [C[0] + d * Math.cos(t) * Math.cos(a * Math.PI / 180), C[1] + d * Math.cos(t) * Math.sin(a * Math.PI / 180), C[2] - d * Math.sin(t)])
        .concat(STOP.azimuths.map(a => [C[0] + d * Math.cos(a * Math.PI / 180), C[1] + d * Math.sin(a * Math.PI / 180), C[2]]))
    fs.writeFileSync(OUT, stl(frame, 'ErgoCai side-read trackball frame (manifold-3d)'))
    fs.writeFileSync(BASE_OUT, stl(base.translate([0, 0, -FLOOR + SPACER.spigotH]), 'ErgoCai side-read trackball base (manifold-3d)'))
    const models = [{name: 'frame', solid: frame, rgb: [0.93, 0.93, 0.95]}, {name: 'base', solid: base, rgb: [0.3, 0.55, 0.9]},
                    {name: 'ball', solid: ballSolid, rgb: [0.78, 0.1, 0.1]},
                    ...supports.map((s, i) => ({name: `ball ${i + 1}`, solid: Manifold.sphere(SUPPORT / 2, 20).translate(s), rgb: [0.55, 0.56, 0.6]}))]
    // (named retainer.js, as the committed cartridge.glb and ErgoCaiLib's STEP of it are)
    if (GLB) fs.writeFileSync(GLB, glb(models, 'ErgoCai retainer.js (manifold-3d)'))
    if (STEP) fs.writeFileSync(STEP, step(models, path.basename(STEP, path.extname(STEP)), 'retainer.js'))
    const bb = frame.boundingBox()
    console.log(`${OUT}: ${(frame.volume() / 1000).toFixed(2)} cm3, ${frame.decompose().length} piece(s), x ${bb.min[0].toFixed(2)}..${bb.max[0].toFixed(2)} ` +
                `y ${bb.min[1].toFixed(2)}..${bb.max[1].toFixed(2)} z ${bb.min[2].toFixed(2)}..${bb.max[2].toFixed(2)}; ball top ${(AXIS.z + R).toFixed(1)} over the board ` +
                `(${(AXIS.z + R + BOARD_TOP).toFixed(1)} over the case's bottom); screws ${SCREW_REACH.toFixed(1)} mm into the inserts`)
    console.log(`${BASE_OUT}: ${(base.volume() / 1000).toFixed(2)} cm3, ${base.decompose().length} piece(s)`)
}

// the steps, in this order: manifold-3d numbers the shapes as they are made, and the files' triangles come in that
// order (the same shapes made in another order make other files)
const main = async () => {
    const shape = shapes(await loadManifold(__dirname, 'set MANIFOLD'))
    const {Manifold, disc} = shape
    const opening = caseOpening(shape)
    let frame = body(shape, opening).add(stopBlock(shape)).add(lensRetainer(shape))
    const arm = hookArm(shape), tab = tongue(shape, opening)
    frame = Manifold.union([frame.subtract(arm.room).subtract(arm.bend).subtract(tab.cut), ...arm.pieces, tab.piece])
    const skin = roundedSkin(shape, frame)
    frame = frame.subtract(skin).add(rimBead(shape))
    // over each screw a way down for it and the screwdriver, through the seat's shell and rim where they overhang it
    // (the hole nearer the ball, 14.5 from the axis, is under the shell however thin)
    for (const [x, y] of HOLES) frame = frame.subtract(disc(SCREW.head + 0.4, x, y, CASE_TOP - 0.01, 50))
    // the visor, added last: its size the biggest that leaves the ball a way in, unless VISOR.k says
    const k = visorK(shape, frame)
    if (k !== null) frame = frame.add(visor(shape, k))
    frame = trimmed(shape, frame, skin)
    check(shape, frame)
    write(shape, frame, baseOf(shape))
}

main().catch(e => { console.error(e); process.exit(1) })
