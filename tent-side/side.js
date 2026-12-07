// The side tenting feet's printed parts, for ErgoCai.ts's *_tent_side cases and assemblies: two feet on each half's
// thumb side, which raise that side TILTS[0] or about TILTS[1] degrees, the half standing on them and on the two
// silicone bumpers by its outer edge (tent/bumper.glb). They are another way to tent the half than the folding legs
// under it (tent/), which they leave as they are.
//
// - The top foot is on the straight inner wall, the thumb foot on the thumbs' outer wall, the one the thumb keys face
//   the user with. So the thumbs stand over a foot too: with both turned down, every key's middle is inside the two
//   tips and the two bumpers.
// - A foot is a block and a leg, both printed, and a half's two feet have the same: one block and one leg, the left
//   half's their mirror images. The block is held on its wall by two M2 countersunk screws into M2 nuts in T-slots of
//   the case's switchplate (ErgoCai.ts outlines._tent_side_nuts), a pocket in its back over a tab of the switchplate
//   (outlines._tent_side_tabs), which keeps it from turning on the wall.
// - The leg turns on a one-way ratchet, as a bicycle's freewheel does. In a recess in the block's outer face is a ring
//   of TEETH sawtooth teeth, and the leg's round root has the same teeth facing them: each tooth a ramp up to a flank
//   straight down. The leg turns on a round sleeve seated on a heat-set insert in the block, which an ordinary screw
//   through a washer on its outer end clamps there; a spring on the sleeve, between the washer and the leg, presses
//   the leg onto the teeth. Bought parts all, they do what a shoulder screw would. Turned one way (toward smaller
//   gear angles), the leg's ramps ride up the block's, and it clicks from tooth to tooth, 360 / TEETH degrees each; the
//   other way the flanks stop it. A leg standing on the table has its tip past straight down, toward its wall's
//   corner, so the table pushes it the way the flanks stop: it holds the half up with no clamp. Nothing is pulled or
//   screwed to set it: the leg only ever turns the free way, round and round: from stowed up over the top and down to
//   the first tilt, on to the second, on past straight down to stowed again.
// - The block's pivot is on its screws' line, the switchplate's middle, and the block is the same over that line as
//   under it but for its marks, so it is both feet's: on the top foot its screws are toward the wall's corner, on the
//   thumb foot it is turned over (180 degrees about the pivot, which keeps the teeth's hand), its screws away from the
//   corner, under the stowed leg. The left half's feet are mirror images, and so are their teeth: block-left and
//   leg-left.
// - Stowed (gear angle 0) a leg lies along its wall inside the case's height, away from the wall's corner. There the
//   flanks keep it from dropping; pushed up, it clicks up.
// - Turned to its angle for a tilt, the leg's round tip is on the table with the half tilted that much. The leg's
//   length and offset, the second tilt and the thumb foot's place along its wall are solved here so that both tips
//   are on the table at both tilts: the first tilt exact, the second the one nearest TILTS[1] that is. The table
//   touches the bumpers' domes, as the folding legs' does (ErgoCai.ts units tentBumper*). Each tilt's gear angle has
//   its tip toward the corner: the table's push turns the leg into the flanks at both, and a 3 N press on any key
//   unloads none of the four supports.
// - Pushing the half along the table, a tip's friction can turn its leg the free way. The spring's force and the
//   ramps' steepness set how hard that is (RATCHET.climb, the torque that turns a leg one tooth on, at the top of the
//   ramp): more than a bare PETG tip's friction gives (0.3 to 0.5), even with the half leant on; a rubber tip's (0.8)
//   passes it then, so the tips are left bare.
// - Marks on the block's rim show the angles; a notch in the leg's root points at them: long lines for stowed; for
//   the tilts short lines for the top foot, dots for the thumb foot, one for the first tilt and two for the second.
//   The block has both feet's (the other foot's point the leg up).
//
// Frame (mm), one per foot: the wall's outer face at x = 0, the case toward +x; y along the wall, 0 at the foot's
// pivot, toward the wall's corner; z = 0 the case's bottom (the bottom plate's underside), z up; the right half's
// foot. The left half's parts are mirror images (x -> -x), placed at the mirrored points. The gear's axis is along x
// at (y 0, z ZP). ErgoCai.ts places each foot at its pivot, the wall's corner shifted CASE.face out and foot.u along
// it, turned with the wall: units tentSide* repeat the feet's u, the block's screws' and tab's places and the T-slot's
// and the tab's sizes (NUT, TAB).
//
// Writes binary STLs to print: block.stl and block-left.stl on their back, the teeth up (two of each for a keyboard);
// leg.stl and leg-left.stl on their outer face, the teeth up (two of each). With --glb, glTF binaries for
// ergogen-gui's 3D view (metres, y up): block.glb (the top foot's) and block-turned.glb (the thumb foot's), each with
// its M2 screws and nuts (so that the view's collision check finds a T-slot that is not where they are), its axle's
// screw, washer and sleeve, and its spring; and leg-<gear angle>.glb, the leg turned to each foot's angle for each
// tilt (ergogen turns a part about z only); *-left.glb the left half's.
//
// usage: node side.js [--out <dir>] [--glb] [--check <dump dir>]
//   manifold-3d (npm install in this folder; or MANIFOLD=<a node_modules folder that has it>)
//   --check: a solids_dump.js dump of ErgoCai.ts (skill ergogen-unpushed-library-check): the blocks' M2 screws and
//   nuts against the case (their T-slots), the axle (its screw's end inside the block), and the switchplate's tab in
//   each block's pocket; the ratchet's teeth: seated at every angle, free a little the free way, stopped the other; every
//   part, at every tilt, intersected with every case layer of the *_tent_side stack and with every other part, in
//   mm3; and each leg turned a full turn round the free way, seated and lifted a tooth, against the case and the
//   other foot;
//   --shift <mm> moves every part that much into the case, which has to overlap
const fs = require('fs')
const path = require('path')
const {pathToFileURL} = require('url')

const arg = name => {
    const i = process.argv.indexOf(`--${name}`)
    return i > 0 ? process.argv[i + 1] : undefined
}

// the walls the feet are on, the right half's (ErgoCai.ts outlines.board, its points from ergogen): a corner of the
// board, the wall's direction from it (degrees), and the stretch of the case's face along it that is flat; the case's
// face out from the board's edge (units tentSideFace) and its height; the bumpers' line (x of their middles) and
// domes (units tentBumper*)
const WALLS = {
    // the straight inner wall, from the board's top left corner (matrix_col1_row0 shifted -2.75kx, 1ky + 3) down to
    // where the case's face meets the thumbs' upper wall
    straight: {corner: [-33.25, 95.5], dir: -90, flat: [0.9, 103.11]},
    // the thumbs' outer wall, from their corner (thumbs_col1_row5 shifted -0.65kx, -0.65ky) toward matrix_col6_row0
    // shifted -2.8kx, -4.7ky, to where the case's face meets the bottom edge's
    thumb: {corner: [-32.003566, -60.712237], dir: 24.699474, flat: [0.9, 105.72]},
}
const CASE = {face: 8, top: 21}
const BUMPER = {x: 138.04, d: 8.0, h: 2.5}
const SEGMENTS = 64
const rad = d => d * Math.PI / 180
// the tilts: the first is exact, the second is solved, the one nearest this number (it names the files)
const TILTS = [10, 15]
// the ratchet's teeth: their number; sawtooth, from radius r0 out to r, each tooth's ramp `ramp` degrees steep at
// every radius (the ridges and the flanks' feet meet on the axis), so the teeth are h high at r, the spring's stroke
// as a tooth goes by; inside r0 the block's recess is flat (the insert's land) and the leg has a hub there, which
// lengthens its bearing on the axle's sleeve (r0 leaves the hub 0.8 mm round the leg's hole); the recess round the
// block's teeth
const TEETH = 36
const GEAR = {r: 7.0, r0: 4.0, ramp: 45, recess: 7.3}
GEAR.h = GEAR.r * 2 * Math.PI / TEETH * Math.tan(rad(GEAR.ramp))
// the block's two screws, at the switchplate's middle (z 8..13 over the case's bottom), the block's pivot too: their
// holes and 90-degree countersinks in the plate (4.4 across at the face: a head's theoretical size); the screws, M2 x
// 10 countersunk (ISO 7046 or ISO 14581: head dk 3.8 across, the length taken with the head), the head sunk 0.25 mm;
// and their nuts, M2 (ISO 4032: s 4 across flats, m 1.6 thick; the hole the screw's size), in the middle of the
// T-slot's pocket, corners up and down
const MOUNT = {z: 10.5, hole: 2.4, head: 4.4, length: 10, d: 2.0, dk: 3.8, sunk: 0.25, s: 4.0, m: 1.6}
const ZP = MOUNT.z
// the block: its plate 5 mm thick, its teeth from the recess's floor (GEAR.h in) out to its face; its rim round the
// recess, which has the angle marks; the pads round its screws, and the screws' y from the pivot (toward the wall's
// corner on the top foot's): the nearer one's head clear of the recess, the two as far apart as the switchplate's
// solid corner by the straight wall's top has room for; how far it stays in from the case's bottom and top
const BLOCK = {t: 5.0, rim: 10.0, pad: 3.5, edge: 0.3, screws: [11, 18.8]}
// the switchplate's tab, on the pivot's other side from the screws (y, block frame), clear of the insert, as far from
// them as the rim has room for: its width along the wall, how far it is out of the case's face, its height (the
// switchplate's); the block's pocket round it `play` wider each side and deeper, and `over` over and under it. If the
// screws' clamp lets the block slip, it turns no more than the tab's and the far nut's play over their distance
const TAB = {y: -5.5, w: 3.0, out: 1.5, h: 5.0, play: 0.1, over: 0.2}
// the angle marks on the rim round the leg's root (radius 7): lines, grooves from radius `short` (`long` for stowed)
// out past the rim's edge, and dots, their middles at radius `dot`, `dotD` across; their width and depth, and a
// pair's distance apart (middle to middle, the leg's pointer between them): `apart` the lines', `dotApart` the dots'
const MARK = {w: 0.6, deep: 0.4, long: 7.3, short: 8.6, apart: 1.4, dot: 8.7, dotD: 1.2, dotApart: 1.8}
// the leg: as thick as it is, 12 mm wide (its bending, which a 6 mm leg let the half rock on) with a round tip of
// half that, and its root as round as the teeth; 0.1 mm off the block's face and teeth; the spring's counterbore in
// its outer face, `bore` across, its floor `floor` over the teeth's feet
const LEG = {t: 4.0, w: 12.0, gap: 0.1, bore: 8.9, floor: 0.8}
// the leg's axle, bought parts that do what a shoulder screw would (one is hard to find): a round sleeve (DREMEC
// 316/3.2X09: brass, nickel plated, 6 across, 3.2 inside, 9 long) seated on the insert, which is flush with the block's
// teeth's feet, the leg's hole round it; a washer on its outer end (ISO 7093-1 / DIN 9021 M3: 9 across, 3.2 inside,
// 0.8 thick), which the spring presses on; and a button head screw (ISO 7380-1 M3 x 12: the head 5.7 across, 1.65
// high, its socket a 2 mm hex) through both into the insert, its end 2.2 mm in, short of the block's back. Screwed
// down, it clamps the washer and the sleeve onto the insert, metal on metal, so that the spring's length is the
// sleeve's whatever the screw's torque
const AXLE = {d: 6.0, bore: 3.2, length: 9, washer: 9.0, washerH: 0.8, thread: 3.0, screw: 12, head: 5.7, k: 1.65, hex: 2.0, hole: 6.2}
// a short M3 heat-set insert in the block (M3 x 3, 4.2 across: its hole 4.0 across, 3.4 deep), and its hole on
// through the block
const INSERT = {hole: 4.0, depth: 3.4, through: 3.4}
// the spring on the sleeve, from the counterbore's floor to the washer: a compression spring of music wire, closed
// and ground ends (Century Spring 76025CS: wire 0.99, 8.26 across outside, 6.25 inside, 10.01 long free, 8.39 N/mm,
// solid at 5.11; its suggested deflection, 5.28, is past solid, so its shortest is solid, 41.11 N)
const SPRING = {wire: 0.99, od: 8.26, id: 6.25, free: 10.01, rate: 8.39, solid: 5.11, shortest: 5.11, most: 41.11}
// the T-slot in the switchplate, from the wall in (x): the screw's slot, and the nut's pocket across it (ErgoCai.ts
// units tentSideSlot*, tentSideNut*); the gap layer under it and the middle layer over it close the pocket
const NUT = {slot: 2.3, slotDepth: 6.5, pocket: 4.3, pocketX0: 3.0, pocketX1: 4.9}
// the feet: the wall, the pivot's place along it from its corner (u; the other foot's is solved), whether its block
// is turned over, its marks, and the leg's gear angle at each tilt (degrees, the tip turning down from stowed, past
// straight down toward the wall's corner; the ratchet turns the leg toward smaller ones). Picked for the support
// they give (a search over the gear's angles from 100 to 160 and the pivots' places, a rigid half on four springs:
// the tips' bending and the bumpers): the only angles there whose tips are on the table at both tilts with no key
// pressed with 3 N unloading any of the four, every key's middle at least 1.5 mm inside them, the table's push about
// each pivot at least 17 mm off it; the top foot's u for its screws in the switchplate's solid corner by the wall's
// top, at least 3.4 mm of acrylic round their T-slots
const FEET = {
    top: {wall: 'straight', u: 24.3, turned: false, mark: 'line', gear: [140, 110]},
    thumb: {wall: 'thumb', turned: true, mark: 'dot', gear: [140, 120]},
}

// A foot's frame on its wall, its pivot u along it: the pivot's point on the case's face (O, z 0) and the turn of the
// frame (+x into the case, +y toward the wall's corner)
const frame = (wall, u) => {
    const w = WALLS[wall], d = [Math.cos(rad(w.dir)), Math.sin(rad(w.dir))], out = [d[1], -d[0]]
    return {O: [w.corner[0] + CASE.face * out[0] + u * d[0], w.corner[1] + CASE.face * out[1] + u * d[1]],
            turn: w.dir + 90, ex: [-out[0], -out[1]], ey: [-d[0], -d[1]]}
}
// The table at tilt t, in the half's frame, is the plane z = Z0(t) + x tan t, which touches the bumpers' domes (sphere
// radius rd, its middle zc over the case's bottom) with the half turned about their line; a point is z - Z0 - x tan t
// over it. The tip's middle at gear angle a is (-(L cos a + delta sin a), ZP - L sin a + delta cos a) in the foot's
// frame; the tip's lowest point is lower by its radius times hypot(1, ey.x tan t) (the round end, in the leg's plane)
// and by the leg's face nearer the table (the inner one on the straight wall, the outer one on the thumbs'). So a
// tip's height over the table is K + L P + delta Q, and K is linear in the foot's u.
const rd = ((BUMPER.d / 2) ** 2 + BUMPER.h ** 2) / (2 * BUMPER.h), zc = rd - BUMPER.h
const Z0 = t => zc - rd / Math.cos(rad(t)) - BUMPER.x * Math.tan(rad(t))
const X1 = -BLOCK.t - LEG.gap, X0 = X1 - LEG.t // the leg's inner and outer faces, foot frame
const height = (wall, u, t, a) => {
    const f = frame(wall, u), T = Math.tan(rad(t)), A = rad(a), ex = f.ex[0], ey = f.ey[0]
    return {K: ZP - Z0(t) - T * (f.O[0] + Math.max(ex * X0, ex * X1)) - LEG.w / 2 * Math.hypot(1, ey * T),
            P: -Math.sin(A) + T * ey * Math.cos(A), Q: Math.cos(A) + T * ey * Math.sin(A)}
}
// For a second tilt t2: the leg's length and offset from the given foot's two tilts; the other foot's u from its
// first; and how far its tip misses the table at t2, which the second tilt makes 0
const given = Object.values(FEET).filter(f => f.u !== undefined), free = Object.values(FEET).filter(f => f.u === undefined)
if (given.length !== 1 || free.length !== 1) throw new Error('side.js: FEET needs one foot with its u, the other without')
const at = t2 => {
    const [G] = given, [S] = free
    const [h, k] = [[TILTS[0], G.gear[0]], [t2, G.gear[1]]].map(([t, a]) => height(G.wall, G.u, t, a))
    const det = h.P * k.Q - k.P * h.Q
    const L = (k.K * h.Q - h.K * k.Q) / det, delta = (k.P * h.K - h.P * k.K) / det
    const s0 = height(S.wall, 0, TILTS[0], S.gear[0]), s1 = height(S.wall, 1, TILTS[0], S.gear[0])
    const u = -(s0.K + L * s0.P + delta * s0.Q) / (s1.K - s0.K)
    const s = height(S.wall, u, t2, S.gear[1])
    return {L, delta, u, miss: s.K + L * s.P + delta * s.Q}
}
// the roots of the miss (bisected where it changes sign, not where it jumps), the one nearest TILTS[1]
let t2
for (let i = 0, step = 0.05; TILTS[0] + 0.5 + i * step < 45; i++) {
    let lo = TILTS[0] + 0.5 + i * step, hi = lo + step
    if (at(lo).miss * at(hi).miss > 0) continue
    for (let k = 0; k < 60; k++) { const mid = (lo + hi) / 2; if (at(lo).miss * at(mid).miss <= 0) hi = mid; else lo = mid }
    const r = (lo + hi) / 2
    if (Math.abs(at(r).miss) < 1e-9 && (t2 === undefined || Math.abs(r - TILTS[1]) < Math.abs(t2 - TILTS[1]))) t2 = r
}
if (t2 === undefined) throw new Error('side.js: no second tilt puts both tips on the table')
const SOLVED = at(t2)
free[0].u = SOLVED.u
// each tilt's angle, by its name in TILTS
const TILT = {[TILTS[0]]: TILTS[0], [TILTS[1]]: t2}
for (const foot of Object.values(FEET)) {
    Object.assign(foot, frame(foot.wall, foot.u))
    foot.flat = [foot.u - WALLS[foot.wall].flat[1], foot.u - WALLS[foot.wall].flat[0]] // the flat face's stretch, foot y
    foot.angle = {0: 0, [TILTS[0]]: foot.gear[0], [TILTS[1]]: foot.gear[1]}
    foot.screws = BLOCK.screws.map(y => foot.turned ? -y : y)
    foot.tab = foot.turned ? -TAB.y : TAB.y
    foot.zp = ZP
    foot.L = SOLVED.L
    foot.delta = SOLVED.delta
    foot.lane = ZP + foot.delta
    foot.tip = a => [-(foot.L * Math.cos(rad(a)) + foot.delta * Math.sin(rad(a))), ZP - foot.L * Math.sin(rad(a)) + foot.delta * Math.cos(rad(a))]
    // the tip's least height over the table at tilt t (by its name), from its point, which the solution makes 0
    foot.over = t => {
        const [y, z] = foot.tip(foot.angle[t]), T = Math.tan(rad(TILT[t])), ex = foot.ex[0], ey = foot.ey[0]
        return z - Z0(TILT[t]) - T * (foot.O[0] + Math.max(ex * X0, ex * X1) + ey * y) - LEG.w / 2 * Math.hypot(1, ey * T)
    }
}
// The block's marks (psi: degrees from its +y toward +z round the pivot): where each foot's leg points at each tilt,
// on the block as that foot has it (turned over: 180 more; the left half's block is the mirror image, its marks where
// they are on the right one); the stowed ones long lines, the others the foot's kind, one for the first tilt, two for
// the second. Two of them nearer than 15 degrees would be read wrong
const norm = p => { const q = ((p % 360) + 360) % 360; return q > 180 ? q - 360 : q }
const MARKS = []
for (const foot of Object.values(FEET)) for (const t of [0, ...TILTS]) {
    const psi = norm(foot.angle[t] + (foot.turned ? 180 : 0)), kind = t ? foot.mark : 'long', n = t === TILTS[1] ? 2 : 1
    const near = MARKS.find(m => Math.abs(norm(m.psi - psi)) < 15)
    if (near) throw new Error(`side.js: the block's marks at ${near.psi} and ${psi} degrees are too close`)
    MARKS.push({psi, kind, n})
}
// The ratchet along the axis (x, foot frame): the block's teeth's feet and the insert's top, where the sleeve sits
// (SEAT); the sleeve's outer end, the washer's underside (HEAD); the counterbore's floor (FLOOR); the spring between
// them seated and with the leg lifted a tooth, and its force then; the teeth's mean radius (pressed evenly over
// r0..r); the torque that turns the leg one tooth on the free way at the top of a ramp, for a friction mu between the
// teeth; how far the screw's head is out of the case's face (the foot's furthest out, stowed), and how far its end
// is into the insert. Every tooth position is 360 / TEETH degrees
const SEAT = -BLOCK.t + GEAR.h, HEAD = SEAT - AXLE.length, FLOOR = X1 - LEG.floor
const RATCHET = (() => {
    const seated = FLOOR - HEAD, lifted = seated - GEAR.h
    const [r, r0] = [GEAR.r, GEAR.r0], rm = 2 / 3 * (r ** 3 - r0 ** 3) / (r ** 2 - r0 ** 2)
    const force = l => SPRING.rate * (SPRING.free - l)
    return {seated, lifted, F1: force(seated), F2: force(lifted), rm, out: -(HEAD - AXLE.washerH - AXLE.k),
            into: HEAD - AXLE.washerH + AXLE.screw - SEAT,
            climb: mu => force(lifted) * rm * Math.tan(rad(GEAR.ramp) + Math.atan(mu)) / 1000} // N m
})()
if (RATCHET.lifted < SPRING.shortest || RATCHET.F2 > SPRING.most) throw new Error(`side.js: the spring is pressed to ${RATCHET.lifted.toFixed(2)} mm, ${RATCHET.F2.toFixed(1)} N: past its suggested ${SPRING.shortest} mm, ${SPRING.most} N`)
if (X0 - GEAR.h - 0.2 < HEAD) throw new Error('side.js: the leg lifted a tooth meets the washer')
if (SPRING.id <= AXLE.d || SPRING.od >= LEG.bore) throw new Error('side.js: the spring does not go on the sleeve or into the counterbore')
for (const foot of Object.values(FEET)) for (const a of Object.values(foot.angle)) if (Math.abs(a / (360 / TEETH) - Math.round(a / (360 / TEETH))) > 1e-9) throw new Error(`side.js: gear angle ${a} is not on a tooth`)

// manifold-3d, and every foot's parts in its frame (the leg stowed): its block, leg, axle (its sleeve, washer and
// screw, and the three as one) and spring, and the block's M2 screws and nuts; pose turns a leg to a gear angle about
// its pivot (also for guide.js)
const build = async () => {
    const where = process.env.MANIFOLD || path.join(__dirname, 'node_modules')
    const entry = [path.join(where, 'manifold-3d', 'manifold.js'), path.join(where, 'node_modules', 'manifold-3d', 'manifold.js')]
        .find(p => fs.existsSync(p))
    if (!entry) throw new Error(`no manifold-3d in ${where}: npm install, or set MANIFOLD`)
    const wasm = await (await import(pathToFileURL(entry).href)).default()
    wasm.setup()
    const {Manifold, CrossSection} = wasm

    // a shape drawn in the wall's plane (y, z), made a slab from x0 to x1 (the turn (u, v, w) -> (w, u, v))
    const slab = (section, x0, x1) => section.extrude(x1 - x0).transform([0, 1, 0, 0, 0, 0, 1, 0, 1, 0, 0, 0, x0, 0, 0, 1])
    const circle = (y, z, r) => CrossSection.circle(r, SEGMENTS).translate([y, z])
    const rect = (y0, y1, z0, z1) => CrossSection.square([y1 - y0, z1 - z0]).translate([y0, z0])
    const stadium = (ya, yb, z, r) => CrossSection.hull([circle(ya, z, r), circle(yb, z, r)])
    // a round rod along x
    const rod = (y, z, r, x0, x1) => slab(circle(y, z, r), x0, x1)
    // a groove in a face at x = face, going `into` (+1: toward +x), from radius r0 to r1 at angle psi (degrees from +y
    // toward +z) round (0, zc0), `off` across; a dot there, at radius r0, d across
    const groove = (zc0, psi, r0, r1, width, face, into, deep, off = 0) => {
        const g = rect(r0, r1, off - width / 2, off + width / 2).rotate(psi).translate([0, zc0])
        return into > 0 ? slab(g, face - 0.01, face + deep) : slab(g, face - deep, face + 0.01)
    }
    const dot = (zc0, psi, r0, d, face, deep, off = 0) => slab(circle(r0, off, d / 2).rotate(psi).translate([0, zc0]), face - 0.01, face + deep)

    // the ratchet's teeth, toward +z from z = 0, GEAR.h high at radius GEAR.r, from GEAR.r0 out: tooth k's ramp rises
    // toward +angle (degrees from +x toward +y) up to its ridge at phase + k * 360 / TEETH, where its flank drops
    // straight down. Each tooth is the hull of the axis's point, the ramp's foot and the ridge (out past GEAR.r, cut to
    // it): the ramp a plane through the axis, as steep at every radius; 0.01 under z = 0 too, into the part it is on, so
    // that it is joined to it (the teeth meet each other only along edges). hand -1 is the mirror image
    const faceGear = (phase, hand = 1) => {
        const p = 360 / TEETH, R = GEAR.r + 1, H = GEAR.h * R / GEAR.r
        const teeth = []
        for (let k = 0; k < TEETH; k++) {
            const top = rad(phase + k * p), foot = rad(phase + (k - hand) * p)
            const at = (a, z) => [R * Math.cos(a), R * Math.sin(a), z]
            teeth.push(Manifold.hull([[0, 0, 0], [0, 0, -0.01], at(foot, 0), at(foot, -0.01), at(top, 0), at(top, -0.01), at(top, H)]))
        }
        return Manifold.union(teeth).intersect(Manifold.cylinder(GEAR.h + 1, GEAR.r, GEAR.r, SEGMENTS).translate([0, 0, -0.01]))
            .subtract(Manifold.cylinder(GEAR.h + 2, GEAR.r0, GEAR.r0, SEGMENTS).translate([0, 0, -1]))
    }
    // the gear's frame (axis +z) into a foot's: teeth facing -x (the block's) or +x (the leg's), its middle at (x, 0, ZP);
    // an angle in it is psi = 90 - angle on the block, angle - 90 on the leg (psi from +y toward +z). Both have their
    // flanks at psi = 0, 10, ..., facing each other when the leg's turn is a multiple of 10 degrees: the block's ramps
    // fall toward +psi, the leg's rise, so that the leg turned toward -psi rides up them and toward +psi meets the flanks
    const blockGear = x => faceGear(90).rotate([0, -90, 0]).translate([x, 0, ZP])     // gear (x, y, z) -> (-z, y, x)
    const legGear = x => faceGear(90).rotate([0, 90, 0]).translate([x, 0, ZP])        // -> (z, y, -x)

    // the block, the top foot's (its screws toward +y): its plate (the rim round the gear and the pads round its
    // screws, hulled), the pocket in its back over the switchplate's tab, the recess and its teeth, the insert's hole
    // and the thread's on through, the screws' holes and heads, the marks
    const block = () => {
        const outline = CrossSection.hull([circle(0, ZP, BLOCK.rim), ...BLOCK.screws.map(y => circle(y, MOUNT.z, BLOCK.pad))])
            .intersect(rect(-BLOCK.rim - 1, Math.max(...BLOCK.screws) + BLOCK.pad + 1, BLOCK.edge, CASE.top - BLOCK.edge))
        const pocket = rect(TAB.y - TAB.w / 2 - TAB.play, TAB.y + TAB.w / 2 + TAB.play, MOUNT.z - TAB.h / 2 - TAB.over, MOUNT.z + TAB.h / 2 + TAB.over)
        let solid = slab(outline, -BLOCK.t, 0)
            .subtract(slab(pocket, -TAB.out - TAB.play, 1))
            .subtract(rod(0, ZP, GEAR.recess, -BLOCK.t - 1, SEAT))
            .add(blockGear(SEAT))
            .subtract(rod(0, ZP, INSERT.hole / 2, SEAT - 0.01, SEAT + INSERT.depth))
            .subtract(rod(0, ZP, INSERT.through / 2, SEAT, 1))
        for (const y of BLOCK.screws) {
            const sink = (MOUNT.head - MOUNT.hole) / 2 // 90 degrees: as deep as it widens
            solid = solid.subtract(rod(y, MOUNT.z, MOUNT.hole / 2, -BLOCK.t - 1, 1))
                .subtract(Manifold.cylinder(sink + 0.01, MOUNT.head / 2, MOUNT.hole / 2, SEGMENTS).rotate([0, 90, 0])
                    .translate([-BLOCK.t - 0.01, y, MOUNT.z]))
        }
        for (const {psi, kind, n} of MARKS) for (let k = 0; k < n; k++) {
            const off = (k - (n - 1) / 2) * (kind === 'dot' ? MARK.dotApart : MARK.apart)
            solid = solid.subtract(kind === 'dot' ? dot(ZP, psi, MARK.dot, MARK.dotD, -BLOCK.t, MARK.deep, off)
                : groove(ZP, psi, kind === 'long' ? MARK.long : MARK.short, BLOCK.rim + 1, MARK.w, -BLOCK.t, 1, MARK.deep, off))
        }
        return solid
    }
    // turned over in the wall's plane, about the pivot (the thumb foot's block): a turn about the gear's axis, so its
    // teeth stay the same
    const turnOver = solid => solid.translate([0, 0, -ZP]).rotate([180, 0, 0]).translate([0, 0, ZP])

    // the leg, stowed: its root round the pivot, its bar from there along the wall (-y) off the pivot by delta, its
    // root and bar joined smoothly; the teeth on its inner face and the hub inside them, as high, the sleeve's hole
    // through both, the spring's counterbore in its outer face; and the pointer, a notch in the root's rim opposite
    // the bar, beside the block's marks
    const leg = () => {
        const root = circle(0, ZP, GEAR.r), r = LEG.w / 2, lane = ZP + SOLVED.delta
        const bar = stadium(0, -SOLVED.L, lane, r)
        const outline = CrossSection.union([root, bar, CrossSection.hull([root, stadium(0, -10, lane, r)])])
        return slab(outline, X0, X1)
            .add(legGear(X1))
            .add(rod(0, ZP, GEAR.r0 - 0.1, X1 - 0.01, X1 + GEAR.h))
            .subtract(rod(0, ZP, AXLE.hole / 2, X0 - 1, X1 + GEAR.h + 1))
            .subtract(rod(0, ZP, LEG.bore / 2, X0 - 1, FLOOR))
            .subtract(groove(ZP, 0, GEAR.r - 0.8, GEAR.r + 1, 0.8, X0, 1, LEG.t - 0.3))
    }
    // a foot's block's M2 screws and nuts, where they are with the block on the wall (--check, and the block's glTF)
    const mounts = foot => {
        const x = -BLOCK.t + MOUNT.sunk, cone = (MOUNT.dk - MOUNT.d) / 2
        const screws = foot.screws.map(y => Manifold.cylinder(cone, MOUNT.dk / 2, MOUNT.d / 2, SEGMENTS).rotate([0, 90, 0])
            .translate([x, y, MOUNT.z]).add(rod(y, MOUNT.z, MOUNT.d / 2, x + cone - 0.01, x + MOUNT.length)))
        const x0 = NUT.pocketX0 + (NUT.pocketX1 - NUT.pocketX0 - MOUNT.m) / 2
        const hex = CrossSection.circle(MOUNT.s / 2 / Math.cos(rad(30)), 6).rotate(30)
        const nuts = foot.screws.map(y => slab(hex.translate([y, MOUNT.z]).subtract(circle(y, MOUNT.z, MOUNT.d / 2)), x0, x0 + MOUNT.m))
        return {screws: Manifold.union(screws), nuts: Manifold.union(nuts)}
    }
    // the axle, screwed down: the sleeve from the insert out to the washer, the washer, and the screw through both, its
    // head on the washer (as a cylinder) and its thread a little under its size; the spring, as a tube, from the
    // washer to the counterbore's floor (the leg seated)
    const sleeve = () => rod(0, ZP, AXLE.d / 2, HEAD, SEAT).subtract(rod(0, ZP, AXLE.bore / 2, HEAD - 1, SEAT + 1))
    const washer = () => rod(0, ZP, AXLE.washer / 2, HEAD - AXLE.washerH, HEAD).subtract(rod(0, ZP, AXLE.bore / 2, HEAD - AXLE.washerH - 1, HEAD + 1))
    const under = HEAD - AXLE.washerH
    const screw = () => rod(0, ZP, AXLE.head / 2, under - AXLE.k, under).add(rod(0, ZP, AXLE.thread / 2 - 0.05, under - 0.01, under + AXLE.screw))
    const spring = () => rod(0, ZP, SPRING.od / 2, HEAD, FLOOR).subtract(rod(0, ZP, SPRING.id / 2, HEAD - 1, FLOOR + 1))
    // the leg turned to gear angle a about its pivot: its tip down from -y is +a about x
    const pose = (foot, solid, a) => solid.translate([0, 0, -foot.zp]).rotate([a, 0, 0]).translate([0, 0, foot.zp])

    const theBlock = block(), theLeg = leg()
    const parts = {}
    for (const [name, foot] of Object.entries(FEET)) {
        const axle = {sleeve: sleeve(), washer: washer(), screw: screw()}
        parts[name] = {block: foot.turned ? turnOver(theBlock) : theBlock, leg: theLeg, ...axle, axle: Manifold.union(Object.values(axle)),
                       spring: spring(), ...mounts(foot)}
    }
    return {wasm, parts, pose, block: theBlock, leg: theLeg}
}

const main = async () => {
    const OUT = arg('out') || __dirname
    const GLB = process.argv.includes('--glb')
    const CHECK = arg('check')
    // for a negative control of --check: every part that much further into the case (mm, toward +x)
    const SHIFT = +(arg('shift') || 0)
    const {wasm, parts, pose, block, leg} = await build()
    const {Manifold} = wasm
    const f = (v, n = 2) => v.toFixed(n)
    console.log(`leg: ${f(SOLVED.L, 3)} (pivot to tip's middle), bar off by ${f(SOLVED.delta, 3)}, stowed in z ${f(ZP + SOLVED.delta - LEG.w / 2)}..` +
                `${f(ZP + SOLVED.delta + LEG.w / 2)}; tilts ${TILTS.map(t => f(TILT[t], 3)).join(' and ')} degrees (the second solved, nearest ${TILTS[1]})`)
    for (const [name, foot] of Object.entries(FEET)) {
        const along = y => f(foot.u - y)
        // the block's stretch along the wall (foot y), and how far it is past the wall's flat face
        const ext = [-BLOCK.rim, Math.max(...BLOCK.screws) + BLOCK.pad], ys = foot.turned ? [-ext[1], -ext[0]] : ext
        const past = Math.max(0, ys[1] - foot.flat[1], foot.flat[0] - ys[0])
        const tips = TILTS.map(t => {
            const [ty] = foot.tip(foot.angle[t]), p = [0, 1].map(k => foot.O[k] + X1 * foot.ex[k] + ty * foot.ey[k])
            return `${t} (${f(TILT[t])} deg): gear ${foot.angle[t]}, tip at (${p.map(v => f(v, 1)).join(', ')}), on the table by ${f(foot.over(t), 6)}`
        })
        console.log(`${name}: pivot ${f(foot.u, 3)} along the wall${given.includes(foot) ? '' : ' (solved)'}, at (${foot.O.map(v => f(v)).join(', ')}) z ${ZP}; ` +
                    `block${foot.turned ? ' turned over' : ''}, screws ${foot.screws.map(along).join(' and ')} along the wall, tab ${along(foot.tab)}, ` +
                    `the block ${f(foot.u - ys[1])}..${f(foot.u - ys[0])} along it, ${f(past)} past its flat; ` +
                    `stowed to ${f(foot.u + foot.L + LEG.w / 2, 1)} of its flat ${WALLS[foot.wall].flat[1]}; ${tips.join('; ')}`)
    }
    console.log(`marks: ${MARKS.map(m => `${m.kind}${m.n > 1 ? ' x2' : ''} at ${f(m.psi, 1)}`).join(', ')}`)
    const R = RATCHET
    console.log(`ratchet: ${TEETH} teeth, ${f(GEAR.h, 3)} high at radius ${GEAR.r} (ramps ${GEAR.ramp} deg), from ${GEAR.r0}; ` +
                `the spring ${f(R.seated)} long seated (${f(R.F1, 1)} N), ${f(R.lifted)} lifted a tooth (${f(R.F2, 1)} N; its least ${SPRING.shortest}, ${SPRING.most} N); ` +
                `a tooth on the free way at the ramp's top ${[0, 0.2, 0.3].map(mu => `${f(R.climb(mu), 3)}`).join(' / ')} N m (teeth's friction 0 / 0.2 / 0.3, mean radius ${f(R.rm)}); ` +
                `the screw's head ${f(R.out, 2)} out of the case's face, its end ${f(R.into, 2)} into the insert`)

    // every solid written is built again from its triangles: that drops the slivers the gear's teeth leave where they
    // meet on the axis (triangles without area, whose normals the 3D view would get wrong), and the left half's
    // mirror images need it anyway (tent.js: manifold-3d 3.5.5's normals of a mirrored solid)
    const rebuilt = solid => new Manifold(solid.getMesh())
    const mirrored = solid => rebuilt(solid.mirror([1, 0, 0]))
    const report = (name, solid) => {
        const b = solid.boundingBox()
        console.log(`${name}: ${f(solid.volume() / 1000)} cm3, ${solid.decompose().length} piece(s), ` +
                    ['x', 'y', 'z'].map((k, i) => `${k} ${f(b.min[i])}..${f(b.max[i])}`).join(' '))
    }
    report('block', block)
    report('leg', leg)
    const toBed = solid => { const b = solid.boundingBox(); return solid.translate([-b.min[0], -b.min[1], -b.min[2]]) }
    // printed: the blocks on their back (the wall's side, x 0), the legs on their outer face, the teeth up
    fs.writeFileSync(path.join(OUT, 'block.stl'), stl(toBed(rebuilt(block).rotate([0, 90, 0])), 'ErgoCai side foot block (manifold-3d)'))
    fs.writeFileSync(path.join(OUT, 'block-left.stl'), stl(toBed(mirrored(block).rotate([0, -90, 0])), 'ErgoCai side foot block-left (manifold-3d)'))
    fs.writeFileSync(path.join(OUT, 'leg.stl'), stl(toBed(rebuilt(leg).rotate([0, -90, 0])), 'ErgoCai side foot leg (manifold-3d)'))
    fs.writeFileSync(path.join(OUT, 'leg-left.stl'), stl(toBed(mirrored(leg).rotate([0, 90, 0])), 'ErgoCai side foot leg-left (manifold-3d)'))
    if (GLB) {
        for (const side of ['', '-left']) {
            const m = side ? mirrored : rebuilt
            for (const [name, foot] of Object.entries(FEET)) {
                const p = parts[name]
                fs.writeFileSync(path.join(OUT, `block${foot.turned ? '-turned' : ''}${side}.glb`), glb([{name: 'block', solid: m(p.block), rgb: [0.86, 0.9, 0.95]},
                    {name: 'm2-screws', solid: m(p.screws), rgb: [0.7, 0.72, 0.75]}, {name: 'm2-nuts', solid: m(p.nuts), rgb: [0.55, 0.57, 0.6]},
                    {name: 'm3-screw', solid: m(p.screw), rgb: [0.7, 0.72, 0.75]}, {name: 'washer', solid: m(p.washer), rgb: [0.62, 0.64, 0.67]},
                    {name: 'sleeve', solid: m(p.sleeve), rgb: [0.8, 0.79, 0.74]}, {name: 'spring', solid: m(p.spring), rgb: [0.45, 0.47, 0.5]}]))
            }
            const angles = [...new Set(Object.values(FEET).flatMap(foot => Object.values(foot.angle)))].sort((a, b) => a - b)
            for (const a of angles) {
                const foot = Object.values(FEET)[0], p = Object.values(parts)[0]
                fs.writeFileSync(path.join(OUT, `leg-${a}${side}.glb`), glb([{name: 'leg', solid: m(pose(foot, p.leg, a)), rgb: [0.95, 0.6, 0.25]}]))
            }
        }
    }
    if (CHECK) check(wasm, parts, pose, CHECK, SHIFT)
}

// Every part at every tilt, in the right half's case frame, against the case layers of the dump (ergogen's STLs, z 0
// at each layer's bottom; stacked as in ErgoCai.ts) and against every other part: the overlaps' volumes, mm3
const check = (wasm, parts, pose, CHECK, SHIFT) => {
    const {Manifold, Mesh} = wasm
    const solidOf = file => {
        const buf = fs.readFileSync(file), view = new DataView(buf.buffer, buf.byteOffset, buf.byteLength), n = view.getUint32(80, true)
        const verts = [], index = new Map(), tris = new Uint32Array(3 * n)
        for (let i = 0; i < n; i++) for (let k = 0; k < 3; k++) {
            const at = 84 + 50 * i + 12 + 12 * k, v = [0, 1, 2].map(j => view.getFloat32(at + 4 * j, true)), key = v.join(',')
            if (!index.has(key)) { index.set(key, verts.length / 3); verts.push(...v) }
            tris[3 * i + k] = index.get(key)
        }
        return new Manifold(new Mesh({numProp: 3, vertProperties: new Float32Array(verts), triVerts: tris}))
    }
    const stack = [['right_bottom', 0], ['right_gap', 3], ['right_switchplate_tent_side', 8], ['right_middle', 13], ['right_top', 18]]
    const layers = stack.map(([name, z]) => [name, solidOf(path.join(CHECK, `${name}.stl`)).translate([0, 0, z])])
    // a foot's solid in the half's frame (SHIFT further in)
    const place = (name, solid) => solid.translate([SHIFT, 0, 0]).rotate([0, 0, FEET[name].turn]).translate([...FEET[name].O, 0])
    let worst = 0
    // an overlap counted: a block's back lies on the case's face, and on the thumbs' wall, at an angle, the STLs' float
    // points make that a film about 1e-6 mm thick, some 1e-4 mm3 under a block
    const TOL = 1e-3
    // each block's M2 screws and nuts in the case: in their T-slots they meet nothing; a slot that is not where its
    // screw is, or not the nut's size, has them in the switchplate's acrylic. So the axle: its screw's end in the block,
    // nothing. And the switchplate in the block's pocket: its tab, TAB.w x TAB.out x TAB.h; nothing if the tab is not
    // where the pocket is
    const plate = layers.find(([n]) => n === 'right_switchplate_tent_side')[1]
    for (const [name, p] of Object.entries(parts)) {
        const foot = FEET[name], hits = []
        for (const [what, solid] of [['screws', p.screws], ['nuts', p.nuts], ['axle', p.axle]]) for (const [lname, layer] of layers) {
            const v = place(name, solid).intersect(layer).volume()
            if (v > TOL) hits.push(`${what} x ${lname} ${v.toFixed(4)}`)
            worst = Math.max(worst, v)
        }
        const y0 = foot.tab - TAB.w / 2 - TAB.play, z0 = MOUNT.z - TAB.h / 2 - TAB.over, size = [TAB.out + TAB.play, TAB.w + 2 * TAB.play, TAB.h + 2 * TAB.over]
        const pocket = Manifold.cube(size).translate([-size[0], y0, z0])
        const tab = place(name, pocket).intersect(plate).volume()
        console.log(`check block-${name}'s M2 screws and nuts (${foot.screws.map(y => (foot.u - y).toFixed(2)).join(', ')} along the wall) and axle: ` +
                    (hits.length ? hits.join('; ') : 'in their T-slots and the block, no overlap') +
                    `; the switchplate in its pocket ${tab.toFixed(3)} mm3 (the tab ${(TAB.w * TAB.out * TAB.h).toFixed(3)})`)
    }
    // the ratchet's teeth, the leg against its block: seated at each of its angles they do not meet; turned 3 degrees
    // the free way (smaller angles) it needs a tenth of a tooth's height per degree off them, the other way most of a
    // tooth: lifted 0.3 h + 0.05 it is clear the free way and meets the flanks the other (mm3)
    {
        const p = parts.top, foot = FEET.top, lift = 0.3 * GEAR.h + 0.05, meet = (a, l) => pose(foot, p.leg, a).translate([-l, 0, 0]).intersect(p.block).volume()
        const seated = Object.values(foot.angle).map(a => meet(a, 0)), free = meet(-3, lift), stopped = meet(3, lift)
        worst = Math.max(worst, ...seated, free)
        console.log(`check teeth: seated at ${Object.values(foot.angle).join(', ')} deg ${seated.map(v => v.toFixed(4)).join(', ')}; lifted ${lift.toFixed(2)}, ` +
                    `3 deg the free way ${free.toFixed(4)}, 3 deg the other ${stopped.toFixed(3)}` +
                    (seated.every(v => v <= TOL) && free <= TOL && stopped > 1 ? ' (one way only)' : ' (WRONG)'))
    }
    for (const t of [0, ...TILTS]) {
        const placed = []
        for (const [name, p] of Object.entries(parts)) {
            placed.push([`block-${name}`, place(name, p.block)], [`leg-${name}`, place(name, pose(FEET[name], p.leg, FEET[name].angle[t]))],
                        [`axle-${name}`, place(name, p.axle)], [`spring-${name}`, place(name, p.spring)],
                        [`m2-screws-${name}`, place(name, p.screws)], [`m2-nuts-${name}`, place(name, p.nuts)])
        }
        const hits = []
        for (let i = 0; i < placed.length; i++) {
            for (const [lname, layer] of layers) {
                const v = placed[i][1].intersect(layer).volume()
                if (v > TOL) hits.push(`${placed[i][0]} x ${lname} ${v.toFixed(4)}`)
                worst = Math.max(worst, v)
            }
            for (let j = i + 1; j < placed.length; j++) {
                const v = placed[i][1].intersect(placed[j][1]).volume()
                if (v > TOL) hits.push(`${placed[i][0]} x ${placed[j][0]} ${v.toFixed(4)}`)
                worst = Math.max(worst, v)
            }
        }
        console.log(`check ${t} deg: ${placed.length} parts, ${layers.length} layers: ${hits.length ? hits.join('; ') : 'no overlap'}`)
    }
    // each leg turned a full turn round the free way (0, -5, ... -355 deg: up over the top first), seated and lifted a
    // tooth (as it is between two clicks), against the case and against the other foot, its leg stowed or at either tilt
    const LIFT = GEAR.h + 0.1, all = Manifold.union(layers.map(([, l]) => l))
    for (const [name, p] of Object.entries(parts)) {
        const foot = FEET[name], other = Object.keys(parts).find(k => k !== name), o = parts[other], fo = FEET[other]
        const fixed = [[`the case`, all], [`block-${other}`, Manifold.union([place(other, o.block), place(other, o.axle), place(other, o.spring)])],
            ...[0, ...TILTS].map(t => [`leg-${other} at ${t} deg`, place(other, pose(fo, o.leg, fo.angle[t]))])]
        const lines = []
        for (const lift of [0, LIFT]) for (const [n, solid] of fixed) {
            const met = []
            for (let a = 0; a > -360; a -= 5) {
                const v = place(name, pose(foot, p.leg, a).translate([-lift, 0, 0])).intersect(solid).volume()
                worst = Math.max(worst, v)
                if (v > TOL) met.push(a)
            }
            lines.push(`${n}${lift ? ` (lifted ${lift.toFixed(2)})` : ''}: ${met.length ? `meets it at ${met.join(', ')} deg` : 'clear'}`)
        }
        console.log(`check full turn leg-${name}: ${lines.join('; ')}`)
    }
    console.log(`check: largest overlap ${worst.toFixed(4)} mm3`)
}

// binary STL, as ergogen writes its cases
const stl = (solid, header) => {
    const {numProp, vertProperties: v, triVerts: t} = solid.getMesh()
    const count = t.length / 3
    const view = new DataView(new ArrayBuffer(84 + 50 * count))
    for (let i = 0; i < header.length; i++) view.setUint8(i, header.charCodeAt(i))
    view.setUint32(80, count, true)
    let at = 84
    for (let i = 0; i < count; i++) {
        const [a, b, c] = [0, 1, 2].map(k => [0, 1, 2].map(axis => v[t[3 * i + k] * numProp + axis]))
        const u = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], w = [c[0] - a[0], c[1] - a[1], c[2] - a[2]]
        const n = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]]
        const len = Math.hypot(...n) || 1
        for (const value of [n[0] / len, n[1] / len, n[2] / len, ...a, ...b, ...c]) {
            view.setFloat32(at, value, true)
            at += 4
        }
        at += 2
    }
    return new Uint8Array(view.buffer)
}

// glTF binary of solids, a mesh each with its normals, in a colour of its own; glTF is in metres with y up
const glb = (parts) => {
    const chunks = [], bufferViews = [], accessors = [], meshes = [], materials = []
    let offset = 0
    const add = (array, target) => {
        const bytes = Buffer.from(array.buffer)
        chunks.push(bytes)
        bufferViews.push({buffer: 0, byteOffset: offset, byteLength: bytes.length, target})
        offset += bytes.length
        return bufferViews.length - 1
    }
    for (const {name, solid, rgb} of parts) {
        const {numProp, vertProperties: v, triVerts: t} = solid.calculateNormals(0, 30).getMesh()
        const count = v.length / numProp
        const positions = new Float32Array(count * 3), normals = new Float32Array(count * 3)
        const min = [Infinity, Infinity, Infinity], max = [-Infinity, -Infinity, -Infinity]
        for (let i = 0; i < count; i++) {
            const [x, y, z, nx, ny, nz] = [0, 1, 2, 3, 4, 5].map(k => v[i * numProp + k])
            const p = [x / 1000, z / 1000, -y / 1000]
            positions.set(p, i * 3)
            normals.set([nx, nz, -ny], i * 3)
            p.forEach((value, k) => { min[k] = Math.min(min[k], value); max[k] = Math.max(max[k], value) })
        }
        const indices = new Uint32Array(t)
        accessors.push({bufferView: add(positions, 34962), componentType: 5126, count, type: 'VEC3', min, max})
        accessors.push({bufferView: add(normals, 34962), componentType: 5126, count, type: 'VEC3'})
        accessors.push({bufferView: add(indices, 34963), componentType: 5125, count: indices.length, type: 'SCALAR'})
        materials.push({name, pbrMetallicRoughness: {baseColorFactor: [...rgb, 1], metallicFactor: 0, roughnessFactor: 0.7}})
        const at = accessors.length - 3
        meshes.push({name, primitives: [{attributes: {POSITION: at, NORMAL: at + 1}, indices: at + 2, material: materials.length - 1}]})
    }
    const binary = Buffer.concat(chunks)
    const json = {
        asset: {version: '2.0', generator: 'ErgoCai side.js (manifold-3d)'},
        scene: 0, scenes: [{nodes: meshes.map((_, i) => i)}], nodes: meshes.map((m, i) => ({mesh: i, name: m.name})),
        meshes, materials, buffers: [{byteLength: binary.length}], bufferViews, accessors,
    }
    const pad = (buffer, fill) => Buffer.concat([buffer, Buffer.alloc((4 - buffer.length % 4) % 4, fill)])
    const jsonChunk = pad(Buffer.from(JSON.stringify(json)), 0x20), binChunk = pad(binary, 0)
    const header = Buffer.alloc(12), jsonHead = Buffer.alloc(8), binHead = Buffer.alloc(8)
    header.writeUInt32LE(0x46546c67, 0); header.writeUInt32LE(2, 4)
    header.writeUInt32LE(12 + 8 + jsonChunk.length + 8 + binChunk.length, 8)
    jsonHead.writeUInt32LE(jsonChunk.length, 0); jsonHead.writeUInt32LE(0x4e4f534a, 4)
    binHead.writeUInt32LE(binChunk.length, 0); binHead.writeUInt32LE(0x004e4942, 4)
    return Buffer.concat([header, jsonHead, jsonChunk, binHead, binChunk])
}

module.exports = {WALLS, CASE, BUMPER, TILTS, TILT, TEETH, GEAR, BLOCK, TAB, MARK, MARKS, LEG, AXLE, SPRING, INSERT, MOUNT, NUT, FEET, ZP, X0, X1, Z0, SEAT, HEAD, FLOOR, RATCHET, SOLVED, build}
if (require.main === module) main().catch(e => { console.error(e); process.exit(1) })
