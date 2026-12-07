// The side feet's assembly guide: a picture for every step (assembly/NN-<step>.png), and assembly/README.md with the
// parts to buy and every step's picture and notes, in Chinese like the pictures' labels. The pictures are drawn by
// three.js in a headless Chrome, of the parts side.js builds and the case ergogen makes of ErgoCai.ts, every part where
// the assemblies ergocai_right_tent_side* put it: the right half's (the left half is its mirror image: block-left and
// leg-left, their teeth the other hand).
//
// usage: ERGOGEN=<ergogen checkout> THREE=<three.min.js, r149> FONT=<a font with Chinese: TTF, OTF or TTC>
//        CHROME=<chrome or chrome-headless-shell> node guide.js <ErgoCai.ts> [--out <dir>]
//   manifold-3d as for side.js (MANIFOLD)
const fs = require('fs')
const os = require('os')
const path = require('path')
const {spawn} = require('child_process')
const {FEET, BUMPER, BLOCK, LEG, MOUNT, AXLE, SPRING, GEAR, TEETH, RATCHET, SEAT, HEAD, FLOOR, TILTS, TILT, X0, X1, Z0, build} = require('./side.js')

const OUT = (i => i > 0 ? process.argv[i + 1] : path.join(__dirname, 'assembly'))(process.argv.indexOf('--out'))
// the picture: its size, the title's band over the drawing, the drawing's height (the notes under it)
const W = 1400, H = 940, TOP = 70, GL_H = 680
const rad = d => d * Math.PI / 180

// 4 x 4 matrices, column-major (as three.js and manifold-3d take them)
const T = (x, y, z) => [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, x, y, z, 1]
const R = (axis, d) => {
    const c = Math.cos(rad(d)), s = Math.sin(rad(d))
    return {x: [1, 0, 0, 0, 0, c, s, 0, 0, -s, c, 0, 0, 0, 0, 1], y: [c, 0, -s, 0, 0, 1, 0, 0, s, 0, c, 0, 0, 0, 0, 1],
            z: [c, s, 0, 0, -s, c, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]}[axis]
}
const mul = (...ms) => ms.reduce((a, b) => {
    const r = Array(16).fill(0)
    for (let c = 0; c < 4; c++) for (let i = 0; i < 4; i++) for (let k = 0; k < 4; k++) r[4 * c + i] += a[4 * k + i] * b[4 * c + k]
    return r
})
const at = (m, [x, y, z]) => [0, 1, 2].map(i => m[i] * x + m[4 + i] * y + m[8 + i] * z + m[12 + i])
// a foot's frame in the half's; its leg turned to gear angle a; d further out from its wall
const F = n => mul(T(...FEET[n].O, 0), R('z', FEET[n].turn))
const P = (n, a) => mul(T(0, 0, FEET[n].zp), R('x', a), T(0, 0, -FEET[n].zp))
const out = d => T(-d, 0, 0)

// the config's case parts and the assemblies (ergogen, as ergogen-gui runs it)
const ergogenRun = async file => {
    const text = fs.readFileSync(file, 'utf8')
    const config = file.endsWith('.ts') ? text.slice(text.indexOf('`') + 1, text.lastIndexOf('`')).replace(/\\([\\`$])/g, '$1') : text
    const ergogen = require(path.join(process.env.ERGOGEN, 'src', 'ergogen.js'))
    const quiet = ['log', 'warn', 'error'].map(k => [k, console[k]])
    quiet.forEach(([k]) => { console[k] = () => {} })
    try { return await ergogen.process(config, true, () => {}) } finally { quiet.forEach(([k, f]) => { console[k] = f }) }
}

// the first font of a TrueType collection as a font file of its own (Chrome takes no collection in @font-face)
const firstFace = buf => {
    if (buf.toString('latin1', 0, 4) !== 'ttcf') return buf
    const start = buf.readUInt32BE(12), n = buf.readUInt16BE(start + 4)
    const head = Buffer.from(buf.subarray(start, start + 12 + 16 * n)), parts = [head]
    let offset = head.length
    for (let i = 0; i < n; i++) {
        const rec = 12 + 16 * i, from = buf.readUInt32BE(start + rec + 8), length = buf.readUInt32BE(start + rec + 12)
        head.writeUInt32BE(offset, rec + 8)
        const data = Buffer.alloc((length + 3) & ~3)
        buf.copy(data, 0, from, from + length)
        parts.push(data)
        offset += data.length
    }
    return Buffer.concat(parts)
}

// the colours: the parts' (the M3 screw stainless, the washer zinc plated, the sleeve nickel plated, the spring bare
// music wire), and the case layers' (the right half's)
const C = {
    block: '#dfe5ec', leg: '#f0a13c', steel: '#b9bec4', dark: '#7d838a', brass: '#d6a92e', screw: '#6c737a', washer: '#b3b9bf',
    sleeve: '#ece6d6', spring: '#c4c9ce',
    bumper: '#44494f', iron: '#9aa0a6', table: '#c9ced4', arrow: '#d93025',
    right_bottom: '#9fb3c8', right_gap: '#b5bfe6', right_switchplate_tent_side: '#6cc0b2', right_middle: '#c7b6e6', right_top: '#a6d6f0',
}

// the steps: their pictures (views of solids, arrows, dashed guide lines and labels; positions in the half's frame,
// mm, z up) and texts
const steps = ({layers, bumpers, solids}) => {
    const top = FEET.top, names = Object.keys(FEET), [lo, hi] = TILTS, about = `约 ${hi}°`
    const o = (m, t, c, extra = {}) => ({m, t, c, ...extra})
    const box = (id, t) => {
        const b = solids[id].transform(t).boundingBox()
        return {min: b.min, max: b.max, mid: [0, 1, 2].map(i => (b.min[i] + b.max[i]) / 2)}
    }
    // id's solid turned by base and moved so that its box starts at (x, y, 0)
    const placed = (id, base, x, y) => { const b = solids[id].transform(base).boundingBox(); return mul(T(x - b.min[0], y - b.min[1], -b.min[2]), base) }
    const caseParts = ({opacity = 1, lift = () => 0, only} = {}) => layers.filter(l => !only || only.includes(l.name))
        .map((l, k) => o(l.name, T(0, 0, l.z + lift(k)), C[l.name], {o: opacity}))
    const bumperParts = () => bumpers.map(b => o('bumper', T(b.x, b.y, b.z || 0), C.bumper))
    // a point of foot n's frame (of its leg turned to gear angle a; d further out), and a direction of it, in the half's
    const fp = (n, p, a = null, d = 0) => at(a === null ? mul(F(n), out(d)) : mul(F(n), out(d), P(n, a)), p)
    const fdir = (n, v) => at(R('z', FEET[n].turn), v)
    // a leg's point about its pivot from gear angle a0 to a1
    const arc = (n, p, a0, a1) => Array.from({length: 33}, (_, i) => fp(n, p, a0 + (a1 - a0) * i / 32))
    const mid = (p, q) => [0, 1, 2].map(i => (p[i] + q[i]) / 2)
    const arrow = (from, to) => ({pts: [from, to]})
    // foot n's parts, its leg at gear angle a: the block (that far out from the wall) with its insert, its M2 screws (m2
    // out) and nuts (in their slots), the leg (leg out; null: none) and its axle and spring (axle 0: screwed down, the
    // spring between the washer and the leg; null: none; or how far out the sleeve, the spring (free), the washer and
    // the screw each are)
    const foot = (n, a, {block = 0, m2 = 0, leg = 0, axle = 0, legO = 1} = {}) => {
        const f = F(n), ft = FEET[n]
        const list = [o(`block-${n}`, mul(f, out(block)), C.block), o('insert', mul(f, out(block), T(SEAT, 0, ft.zp)), C.brass, {metal: 0.5}),
            o(`m2s-${n}`, mul(f, out(m2)), C.steel, {metal: 0.4}), o(`m2n-${n}`, f, C.dark, {metal: 0.4})]
        if (leg !== null) {
            list.push(o(`leg-${n}`, mul(f, out(leg), P(n, a)), C.leg, {o: legO}))
            if (axle !== null) {
                const [sleeve, spring, washer, screw] = axle || [0, 0, 0, 0]
                list.push(o('sleeve', mul(f, out(sleeve)), C.sleeve, {metal: 0.2}), o(axle ? 'spring-free' : 'spring', mul(f, out(spring)), C.spring, {metal: 0.5}),
                          o('washer', mul(f, out(washer)), C.washer, {metal: 0.5}), o('screw', mul(f, out(screw)), C.screw, {metal: 0.4}))
            }
        }
        return list
    }
    // the middle of foot n's block along its wall (foot y)
    const blockMid = n => (FEET[n].turned ? -1 : 1) * (Math.max(...BLOCK.screws) + BLOCK.pad - BLOCK.rim) / 2
    // foot m's mark for tilt t on its block (radius r)
    const markAt = (m, t, r) => fp(m, [-BLOCK.t, r * Math.cos(rad(FEET[m].angle[t])), FEET[m].zp + r * Math.sin(rad(FEET[m].angle[t]))])
    // the half standing on the table at tilt t (by its name): its parts, the table, and a point turned with it
    const standing = t => {
        const deg = TILT[t], tilt = R('y', deg), z = Z0(deg) * Math.cos(rad(deg))
        const objs = [...caseParts(), ...names.flatMap(n => foot(n, FEET[n].angle[t])), ...bumperParts()].map(x => ({...x, t: mul(tilt, x.t)}))
        objs.push(o('table', T(40, 10, z - 4), C.table, {e: false}))
        return {deg, z, objs, turn: p => at(tilt, p), cam: {target: [30, 10, z + 30], dir: [-0.55, -1, 0.38], dist: 470},
                tip: n => { const p = at(mul(tilt, F(n), P(n, FEET[n].angle[t])), [X0 + LEG.t / 2, -FEET[n].L, FEET[n].lane]); return [p[0], p[1], p[2] - LEG.w / 2] }}
    }

    const list = []
    // 1: the parts of one half, laid out as printed or as bought, and the new switchplate
    {
        const objs = [], labels = []
        const lay = (id, base, x, y, color, extra = {}) => { const t = placed(id, base, x, y); objs.push(o(id, t, color, extra)); return box(id, t) }
        const width = (id, base) => { const b = solids[id].transform(base).boundingBox(); return b.max[0] - b.min[0] }
        // printed: the blocks back down, the legs outer face down, their teeth up; two of each
        const printed = [['block', R('y', 90), C.block, '块 ×2（两只脚同一个）\nblock.stl（左半用 block-left.stl）'], ['block', R('y', 90), C.block],
                         ['leg', R('y', -90), C.leg, '腿 ×2\nleg.stl（左半用 leg-left.stl）'], ['leg', R('y', -90), C.leg]]
        printed.forEach(([id, base, color, text], k) => {
            const b = lay(id, base, 44 * k, 0, color)
            labels.push(text ? {text, at: [b.mid[0], b.max[1] - 4, b.max[2]], dx: 40, dy: -42} : {text: '', at: [b.mid[0], b.max[1] - 4, b.max[2]], to: labels.length - 1})
        })
        const centre = (44 * 3 + width('leg', R('y', -90))) / 2
        // bought: the axle's parts and the springs standing on their heads and ends, four in a row
        const bought = [
            ['screw', R('y', -90), C.screw, 2, 10, `M3×${AXLE.screw} 圆头螺丝 ×2\nISO 7380，内六角`],
            ['washer', R('y', -90), C.washer, 2, 12, `M3 大垫圈 ×2\nDIN 9021，Ø${AXLE.washer}×${AXLE.washerH}`],
            ['sleeve', R('y', -90), C.sleeve, 2, 10, `圆柱套管 ×2\nØ${AXLE.d}×${AXLE.length}，内孔 ${AXLE.bore}`],
            ['spring-free', R('y', -90), C.spring, 2, 12, `压缩弹簧 ×2\n外径 ${SPRING.od}，长 ${SPRING.free}`],
            ['insert', R('y', -90), C.brass, 2, 8, 'M3×3 热熔铜螺母 ×2\n外径约 4.2'],
            ['m2s', R('z', 90), C.steel, 4, 6, 'M2×10 沉头螺丝 ×4'],
            ['m2n', R('y', -90), C.dark, 4, 7, 'M2 六角螺母 ×4'],
            ['bumper', R('x', 180), C.bumper, 4, 11, 'Ø8×2.5 硅胶脚垫 ×4\n（2 个新加，2 个原有）'],
        ]
        bought.forEach(([id, base, color, count, step, text], k) => {
            const w = (count - 1) * step + width(id, base), x0 = centre + 57 * (k % 4 - 1.5) - w / 2, y = k < 4 ? -44 : -92
            const bs = Array.from({length: count}, (_, i) => lay(id, base, x0 + i * step, y, color, {metal: color === C.bumper ? 0 : 0.4}))
            labels.push({text, at: [(bs[0].min[0] + bs[count - 1].max[0]) / 2, y, 0], dx: 0, dy: 34})
        })
        const plate = layers.find(l => l.name === 'right_switchplate_tent_side'), zt = plate.z + plate.height
        const slots = names.map(n => FEET[n].screws.map(y => fp(n, [4, y, zt])))
        const tabs = names.map(n => fp(n, [-0.75, FEET[n].tab, zt]))
        list.push({key: 'parts', title: '准备零件（一半的量）', views: [
            {rect: [0, 0, 0.6, 1], cam: {dir: [0, -0.55, 1], pad: 0.9}, objs, labels},
            {rect: [0.6, 0.03, 0.39, 0.94], frame: true, caption: '新的 switchplate（5 mm 亚克力）\nright_switchplate_tent_side，换掉 right_switchplate',
             cam: {dir: [0, -0.3, 1], pad: 0.95}, objs: [o(plate.name, T(0, 0, plate.z), C[plate.name])],
             labels: [{text: 'T 形槽 ×2、凸台\n（直侧壁）', at: slots[0][0], dx: 90, dy: -20}, {text: '', at: slots[0][1], to: 0}, {text: '', at: tabs[0], to: 0},
                      {text: 'T 形槽 ×2、凸台\n（拇指外侧壁）', at: slots[1][0], dx: 50, dy: 70}, {text: '', at: slots[1][1], to: 3}, {text: '', at: tabs[1], to: 3}]},
        ], notes: [
            '打印件用 PETG，不用支撑：块背面朝下，腿外侧面朝下，齿都朝上（就是图里的摆法）。',
            '右半用 block.stl 和 leg.stl，左半用它们的镜像 block-left.stl 和 leg-left.stl，各打 2 个（一半的两只脚，块一样，腿也一样）。锯齿有方向，左右不能混用。五金件见图，另一半数量一样。',
            '亚克力只换 switchplate：right_switchplate_tent_side（左半 left_switchplate_tent_side），多了 4 个 T 形槽和 2 个伸出侧面 1.5 mm 的小凸台（给块定位，防止它转），别的层不变。右半装侧面轨迹球模块时，用 right_switchplate_side_tent_side 换掉 right_switchplate_side。',
        ]})
    }
    // 2: the heat-set insert into each block, flush with the flat land in the middle of its teeth
    {
        const zp = top.zp, up = R('y', 90), ins = mul(up, T(SEAT, 0, zp)), lift = 13, land = -SEAT
        list.push({key: 'insert', title: '在块上压入热熔铜螺母', views: [
            {rect: [0, 0, 0.6, 1], cam: {target: [zp, 4, 12], dir: [0.55, -1, 0.85], dist: 150},
             objs: [o('block', up, C.block), o('insert', mul(T(0, 0, lift), ins), C.brass, {metal: 0.5}), o('iron', T(zp, 0, land + lift + 0.6), C.iron, {metal: 0.6})],
             arrows: [arrow([zp + 9, 0, 26], [zp + 9, 0, 10])],
             labels: [{text: 'M3×3 热熔铜螺母', at: [zp - 2.1, 0, land + lift - 1.5], dx: -170, dy: 0},
                      {text: '烙铁 220–240 °C', at: [zp - 2.8, 0, 36], dx: -150, dy: -10},
                      {text: '齿中间的 Ø4.0 孔', at: [zp - 2, 0, land], dx: -150, dy: 80}]},
            {rect: [0.6, 0.05, 0.39, 0.9], frame: true, caption: '压好以后（剖开看）', cam: {target: [zp, 0, 3], dir: [0.25, -1, 0.5], dist: 58},
             objs: [o('block-cut', up, C.block), o('insert-cut', ins, C.brass, {metal: 0.5})],
             labels: [{text: '铜螺母顶面和齿中间的\n平台平齐', at: [zp + 1.8, 0, land], dx: 30, dy: -100}]},
        ], notes: [
            '块的齿面朝上放平。烙铁 220–240 °C，把铜螺母竖直放在齿中间的 Ø4.0 孔上，慢慢压进去。',
            '压到铜螺母顶面和齿中间那圈平台平齐为止，冷下来之前别动它，旁边挤出来的一圈塑料刮平。轴的套管就顶在铜螺母上（金属顶金属）：宁可高出一点（0.1–0.2 mm，弹簧只松不到 2 N），别压深了（套管会压在塑料上，夹不牢）。',
            '每个块都要装（一半 2 个）。',
        ]})
    }
    // 3: the case up to the switchplate, and the M2 nuts into its T-slots
    {
        const base = caseParts({only: ['right_bottom', 'right_gap', 'right_switchplate_tent_side']})
        const nutsAt = n => FEET[n].screws.map(y => fp(n, [3.95, y, MOUNT.z]))
        // a close view of foot n's nuts (those at indices which), each over its slot
        const close = (n, which, rect, caption, dist) => {
            const p = nutsAt(n).filter((q, i) => which.includes(i)), c = p.length > 1 ? mid(p[0], p[1]) : p[0]
            return {rect, frame: true, caption, cam: {target: [c[0], c[1], MOUNT.z], dir: fdir(n, [0.55, -0.3, 1]), dist},
                    objs: [...base, o(`m2n-${n}`, mul(T(0, 0, 12), F(n)), C.dark, {metal: 0.4})],
                    arrows: p.map(q => arrow([q[0], q[1], q[2] + 9.4], [q[0], q[1], q[2] + 3.4])),
                    labels: [{text: 'M2 螺母竖着放\n六角的两个尖朝上下', at: [p[p.length - 1][0], p[p.length - 1][1], p[p.length - 1][2] + 12], dx: 70, dy: 120}]}
        }
        const nt = nutsAt('top'), nb = nutsAt('thumb')
        list.push({key: 'nuts', title: '装到 switchplate，把 M2 螺母放进它的 T 形槽', views: [
            {rect: [0, 0, 0.5, 1], cam: {dir: [-0.3, -0.75, 1], pad: 0.86}, objs: [...base, ...names.map(n => o(`m2n-${n}`, F(n), C.dark, {metal: 0.4}))],
             labels: [{text: '直侧壁：2 颗', at: nt[0], dx: 120, dy: -40}, {text: '', at: nt[1], to: 0},
                      {text: '拇指外侧壁：2 颗', at: nb[1], dx: 80, dy: -90}, {text: '', at: nb[0], to: 2},
                      {text: '新的 switchplate', at: [110, 60, 13], dx: 60, dy: -50}]},
            close('top', [0, 1], [0.5, 0, 0.5, 0.5], '直侧壁上端的两个槽', 78),
            close('thumb', [0, 1], [0.5, 0.5, 0.5, 0.5], '拇指外侧壁的两个槽', 78),
        ], notes: [
            '照平常的顺序装底板、gap 层、PCB，再装新的 switchplate（right_switchplate_tent_side），先不装 middle。',
            '4 颗 M2 螺母竖着从上面放进 switchplate 上 T 形槽横着的那一段，六角的两个尖朝上下：直侧壁 2 颗，拇指外侧壁 2 颗。',
            '一定要在装 middle 之前放。装好以后螺母被 gap 层和 middle 夹住，掉不出来，也转不动。',
            'switchplate 侧面每面墙伸出一个 1.5 mm 的小凸台（在两个槽的一侧），是给块定位的，装的时候别磕断。',
        ]})
    }
    // 4: the rest of the case
    {
        const lift = k => 18 * k
        const k = layers.findIndex(l => l.name === 'right_switchplate_tent_side')
        const objs = [...caseParts({lift}), ...names.map(n => o(`m2n-${n}`, mul(T(0, 0, lift(k)), F(n)), C.dark, {metal: 0.4}))]
        const text = {right_bottom: '底板 right_bottom', right_gap: 'gap 层 right_gap（PCB 在它里面）',
                      right_switchplate_tent_side: 'switchplate right_switchplate_tent_side（螺母已放好）', right_middle: 'middle', right_top: 'top'}
        list.push({key: 'case', title: '装好壳体', views: [
            {rect: [0, 0, 1, 1], cam: {dir: [-0.55, -0.9, 0.62], pad: 0.8}, objs,
             labels: layers.map((l, k) => ({text: text[l.name] || l.name, at: [-41.25, 40, l.z + lift(k) + l.height / 2], dx: -140, dy: 0}))},
        ], notes: [
            '再装 middle、top，拧上壳体螺丝。',
            '装 middle 时别碰歪 switchplate，螺母不要从槽里滑出来。',
        ]})
    }
    // 5: the blocks onto the walls, over the switchplate's tabs
    {
        const view = (n, rect, caption) => {
            const ft = FEET[n], ym = blockMid(n)
            return {rect, frame: true, caption, cam: {target: fp(n, [-16, ym, 9]), dir: fdir(n, [-0.62, -0.5, 0.55]), dist: 150},
                objs: [...caseParts(), ...foot(n, 0, {block: 14, m2: 30, leg: null})],
                arrows: [arrow(fp(n, [-12, ft.tab, MOUNT.z + 6]), fp(n, [-4, ft.tab, MOUNT.z + 6])), ...ft.screws.map(y => arrow(fp(n, [-24, y, MOUNT.z]), fp(n, [-20, y, MOUNT.z])))],
                guides: [...ft.screws.map(y => [fp(n, [-25, y, MOUNT.z]), fp(n, [3.5, y, MOUNT.z])]), [fp(n, [-14, ft.tab, MOUNT.z]), fp(n, [-0.75, ft.tab, MOUNT.z])]],
                labels: [{text: '块背面的槽\n套住 switchplate 的凸台', at: fp(n, [-0.75, ft.tab, MOUNT.z + 2.5]), dx: 60, dy: -110},
                         {text: 'M2×10 沉头螺丝 ×2\n拧进槽里的螺母，贴紧就停', at: fp(n, [-30, ft.screws[1], MOUNT.z]), dx: -60, dy: 110},
                         {text: '', at: fp(n, [-30, ft.screws[0], MOUNT.z]), to: 1}]}
        }
        list.push({key: 'blocks', title: '把块装到壳的侧面', views: [view('top', [0, 0, 0.5, 1], '顶脚：直侧壁上端，螺丝朝墙角'), view('thumb', [0.5, 0, 0.5, 1], '拇指脚：拇指外侧壁，同一个块转 180°\n螺丝在远离墙角的一边')], notes: [
            '一半的两个块是同一个零件（右半 block，左半 block-left）。顶脚的块装在直侧壁上端，两颗螺丝在靠墙角的一边；拇指脚的块装在拇指外侧壁上，转 180°，两颗螺丝在远离墙角的一边。背面的槽对不上凸台就贴不平，装不反。',
            '块背面的槽套住 switchplate 伸出来的小凸台，背面贴紧壳的侧面。每个块两颗 M2×10 沉头螺丝，从块外面穿过去，拧进 switchplate 槽里的 M2 螺母。',
            '拧到块贴紧、不晃就停，别太用力（亚克力会裂）。亚克力上不要用螺纹胶。',
        ]})
    }
    // 6: the legs, on their axles: the top foot's (the thumb foot's the same), its parts apart along the axis in the
    // order they go on, and a section of it through its pivot, square to the wall (the solids cut-*), the leg seated
    {
        const n = 'top', ft = top, zp = ft.zp, ym = -ft.L * 0.55, rm = (SPRING.od - SPRING.wire) / 2, under = HEAD - AXLE.washerH
        // how far out each part is: the leg, then the sleeve, the spring (free), the washer and the screw, each `gap`
        // out of the one before
        const gap = 4, legOut = 14, sleeveOut = SEAT - (X0 - legOut - gap), springOut = SPRING.free + sleeveOut + gap
        const washerOut = springOut + gap, screwOut = AXLE.screw + washerOut + gap, far = under - AXLE.k - screwOut
        // the spring's force as the screw's thread meets the insert, the washer that far out still
        const start = SPRING.rate * (SPRING.free - RATCHET.seated - RATCHET.into)
        const exploded = {rect: [0, 0, 0.5, 1], frame: true, caption: '顶脚（拇指脚一样）', cam: {target: fp(n, [-33, ym + 26, 10]), dir: fdir(n, [-0.5, -0.62, 0.6]), dist: 205},
            objs: [...caseParts(), ...foot(n, 0, {leg: legOut, axle: [sleeveOut, springOut, washerOut, screwOut]})],
            arrows: [arrow(fp(n, [-18, ym, ft.lane]), fp(n, [-7, ym, ft.lane])),
                     arrow(fp(n, [far, 0, zp - 8]), fp(n, [X0 - legOut - 1, 0, zp - 8]))],
            guides: [[fp(n, [far - 3, 0, zp]), fp(n, [-3, 0, zp])]],
            labels: [{text: '腿：齿对着块的齿\n沿着墙放（收起的位置）', at: fp(n, [X0 - legOut, ym - 14, ft.lane]), dx: 40, dy: 110},
                     {text: '腿根的缺口对准\n块上的长刻线', at: fp(n, [X0 - legOut, GEAR.r - 0.4, zp]), dx: 120, dy: -110},
                     {text: '', at: fp(n, [-BLOCK.t, 9, zp]), to: 1},
                     {text: `① 套管 Ø${AXLE.d}×${AXLE.length}：穿进腿的孔\n顶到铜螺母上`, at: fp(n, [(HEAD + SEAT) / 2 - sleeveOut, 0, zp - AXLE.d / 2]), dx: 30, dy: 120},
                     {text: '② 弹簧套在套管外面\n落进腿的沉孔', at: fp(n, [HEAD + SPRING.free / 2 - springOut, 0, zp + SPRING.od / 2]), dx: -40, dy: -150},
                     {text: '③ 大垫圈', at: fp(n, [HEAD - AXLE.washerH / 2 - washerOut, 0, zp - AXLE.washer / 2]), dx: -60, dy: 110},
                     {text: `④ M3×${AXLE.screw} 圆头螺丝\n${AXLE.hex} mm 内六角`, at: fp(n, [far + 1, 0, zp + AXLE.head / 2]), dx: -40, dy: -110}]}
        const cut = {rect: [0.5, 0, 0.5, 1], frame: true, caption: '装好以后（从支点剖开看）', cam: {target: fp(n, [-5, 0, zp]), dir: fdir(n, [-0.35, -1, 0.3]), dist: 96},
            objs: [...layers.map(l => o(`cut-${l.name}`, T(0, 0, l.z), C[l.name])), o('cut-block', F(n), C.block), o('cut-leg', F(n), C.leg),
                   o('cut-insert', F(n), C.brass, {metal: 0.5}), o('cut-sleeve', F(n), C.sleeve, {metal: 0.2}), o('cut-washer', F(n), C.washer, {metal: 0.5}),
                   o('cut-screw', F(n), C.screw, {metal: 0.4}), o('cut-spring', F(n), C.spring, {metal: 0.5})],
            labels: [{text: '螺丝头和垫圈把套管\n压在铜螺母上（金属顶金属）', at: fp(n, [under - AXLE.k / 2, 0, zp + AXLE.head / 2]), dx: -20, dy: -100},
                     {text: '弹簧把腿压在齿上', at: fp(n, [(HEAD + FLOOR) / 2, 0, zp - rm]), dx: -60, dy: 110},
                     {text: '两圈锯齿：块的和腿的', at: fp(n, [(X1 + SEAT) / 2, 0, zp + (GEAR.r + GEAR.r0) / 2]), dx: 60, dy: -120},
                     {text: '铜螺母', at: fp(n, [SEAT + 1.5, 0, zp - 2.1]), dx: 70, dy: 110},
                     {text: `螺丝只进铜螺母 ${RATCHET.into.toFixed(1)} mm，不出块`, at: fp(n, [SEAT + RATCHET.into - 0.4, 0, zp + AXLE.thread / 2]), dx: 50, dy: -60}]}
        list.push({key: 'legs', title: '装腿：套管、弹簧、垫圈和螺丝', views: [exploded, cut], notes: [
            '腿的齿面对着块的齿，沿着墙朝远离墙角的方向放（收起的位置），腿根的缺口对准块上的长刻线。',
            `① 套管从外面穿进腿的孔，顶到铜螺母上；② 弹簧套在套管外面，落进腿的沉孔；③ 放上大垫圈；④ M3×${AXLE.screw} 圆头螺丝穿过垫圈和套管，压着弹簧（约 ${start.toFixed(0)} N）拧进铜螺母，用 ${AXLE.hex} mm 内六角扳手拧到垫圈压紧套管、套管压紧铜螺母，再稍微拧紧一点（别拧到铜螺母跟着转）。`,
            '装好以后腿被弹簧压在齿上：往下压不动，往上扳会咔哒咔哒一齿一齿地走。左半用 leg-left，配 block-left。',
            '右半的腿往前转是这颗螺丝松开的方向，弹簧只带它约 0.02–0.03 N·m，拧紧了带不动；螺丝只在铜螺母里，碰不到亚克力。',
        ]})
    }
    // 7: the bumpers under the bottom plate
    {
        const outer = bumpers.filter(b => /^tent-bumper/.test(b.name)), inner = bumpers.filter(b => /^tent-side-bumper/.test(b.name))
        const p = b => [b.x, b.y, -2.5]
        list.push({key: 'bumpers', title: '贴脚垫（从下面看）', views: [
            {rect: [0, 0, 1, 1], cam: {dir: [0.1, -0.25, -1], up: [0, 1, 0], pad: 0.78}, objs: [...caseParts(), ...names.flatMap(n => foot(n, 0)), ...bumperParts()],
             labels: [{text: '外侧 2 个\n和折叠腿那套一样', at: p(outer[0]), dx: -150, dy: 160}, {text: '', at: p(outer[1]), to: 0},
                      {text: '内侧 2 个\n新加的', at: p(inner[0]), dx: 150, dy: 200}, {text: '', at: p(inner[1]), to: 2}]},
        ], notes: [
            '把整半翻过来，在底板下面贴 4 个 Ø8×2.5 硅胶脚垫，位置见图（从下面看，左右是反的）。',
            '外侧 2 个和折叠腿那套的位置一样；内侧 2 个是新加的：一个在直侧壁上端，一个在拇指区的角上。',
            '收起平放时 4 个脚垫着地；立起来时是外侧 2 个脚垫和两个脚尖着地。',
        ]})
    }
    // 8: turning a leg to a tilt's mark: only ever the free way (smaller gear angles), up over the top
    {
        const n = 'top', ft = top, tipAt = [X0 - 1, -0.85 * ft.L, ft.lane], end = [X0, -ft.L, ft.lane]
        const sweep = {pts: arc(n, tipAt, -6, ft.angle[lo] - 360 + 10)}
        const teeth = m => (FEET[m].angle[lo] - FEET[m].angle[hi]) / (360 / TEETH)
        // the push at the tip that turns a leg a tooth on (the teeth's friction 0.2)
        const push = RATCHET.climb(0.2) / (ft.L / 1000)
        // the way round there, arriving at the first tilt's mark
        const faceArc = m => arc(m, [X0 - 1, -12, FEET[m].lane], FEET[m].angle[lo] + 50, FEET[m].angle[lo] + 8)
        const face = (m, rect, caption, labels) => ({rect, frame: true, caption,
             cam: {target: fp(m, [-5, -1, FEET[m].zp - 4]), dir: fdir(m, [-1, 0, 0.06]), dist: 80},
             objs: [...caseParts(), ...foot(m, FEET[m].angle[lo])], arrows: [{pts: faceArc(m)}], labels})
        list.push({key: 'angle', title: `调到 ${lo}° 或${about}`, views: [
            {rect: [0, 0, 0.34, 1], frame: true, caption: '① 只往一个方向转：\n往上翻过顶，再往墙角那边放下',
             cam: {target: fp(n, [-10, 0, ft.zp + 6]), dir: fdir(n, [-1, 0, 0.1]), dist: 420},
             objs: [...caseParts(), ...foot(n, ft.angle[lo]), o(`leg-${n}`, mul(F(n), P(n, 0)), C.leg, {o: 0.3})],
             arrows: [sweep],
             labels: [{text: '收起（长线）', at: fp(n, end, 0), dx: -20, dy: 90},
                      {text: '咔哒、咔哒……\n一齿 10°', at: sweep.pts[14], dx: 50, dy: -40},
                      {text: `${lo}°（一条短线）`, at: fp(n, end, ft.angle[lo]), dx: 30, dy: 80}]},
            face('top', [0.34, 0, 0.33, 1], `② 顶脚：转到短线\n图里是 ${lo}°`, [
                {text: '长线：收起', at: markAt('top', 0, 9.8), dx: -40, dy: -90}, {text: `一条短线：${lo}°`, at: markAt('top', lo, 9.8), dx: 60, dy: -60},
                {text: `两条短线：${about}`, at: markAt('top', hi, 9.8), dx: -90, dy: -110},
                {text: '腿根的缺口（指针）\n对准要的记号', at: fp('top', [X0, 6.6, top.zp], top.angle[lo]), dx: 40, dy: 150}]),
            face('thumb', [0.67, 0, 0.33, 1], `② 拇指脚：转到圆点\n图里是 ${lo}°`, [
                {text: '长线：收起', at: markAt('thumb', 0, 9.8), dx: -40, dy: -90}, {text: `一个圆点：${lo}°`, at: markAt('thumb', lo, 8.7), dx: 60, dy: -60},
                {text: `两个圆点：${about}`, at: markAt('thumb', hi, 8.7), dx: -90, dy: -110},
                {text: '只往这边转\n反方向转不动', at: faceArc('thumb')[12], dx: 60, dy: 170}]),
        ], notes: [
            `腿只往一个方向转，像自行车的飞轮：从收起的位置往上翻过顶，再往墙角那边放下，每 ${360 / TEETH}° 咔哒一声（一齿），反方向转不动。不用松螺丝，也不用拉；在脚尖用约 ${push.toFixed(0)} N 就能扳过一齿。`,
            `顶脚转到短线，拇指脚转到圆点：一个是 ${lo}°，两个是${about}（${TILT[hi].toFixed(1)}°），长线是收起。从 ${lo}° 再往前转 ${teeth('top')} 齿（顶脚）、${teeth('thumb')} 齿（拇指脚）就是${about}。`,
            `从${about}回到 ${lo}° 要接着往前转一整圈：过竖直向下、收起、再翻过顶。腿朝下转的时候把这一半拿起来，别让脚尖顶着桌面。`,
            '块上还有别的记号，是给另一只脚用的（转到那里腿朝上），不用管。两只脚调到同一档；另一半按同样的记号调，两半的角度就一样。',
        ]})
    }
    // 9: the half standing on the table at both tilts
    {
        const view = (t, rect) => {
            const s = standing(t), outer = bumpers.filter(b => /^tent-bumper/.test(b.name)).map(b => s.turn([b.x, b.y, -2.5]))
            return {rect, frame: true, caption: t === s.deg ? `${t}°` : `约 ${t}°（${s.deg.toFixed(1)}°）`, cam: s.cam, objs: s.objs,
                    labels: [{text: '顶脚脚尖', at: s.tip('top'), dx: 30, dy: -120}, {text: '拇指脚脚尖', at: s.tip('thumb'), dx: -60, dy: 70},
                             {text: '外侧脚垫（后面还有一个）', at: outer[1], dx: -30, dy: 90}]}
        }
        list.push({key: 'tented', title: '立起来的样子', views: TILTS.map((t, i) => view(t, [i / 2, 0, 0.5, 1])), notes: [
            `调好以后，整半站在两个脚尖和外侧两个脚垫上。桌面往上顶脚尖，正好是齿挡住的方向，腿不会被压回去。所有键（包括拇指键）都在这四个点围成的范围里面，${lo}° 时离边最少 12 mm，${about}时最少 1.6 mm。`,
            '算下来按任何一个键（3 N），四个支点都不会离开桌面，键最多下沉 0.07 mm。',
        ]})
    }
    // 10: stowing, on round the same way
    {
        const objs = [...caseParts(), ...names.flatMap(n => foot(n, 0)), ...names.map(n => o(`leg-${n}`, mul(F(n), P(n, FEET[n].angle[lo])), C.leg, {o: 0.25})), ...bumperParts()]
        const arrows = names.map(n => ({pts: arc(n, [X0 - 1, -0.7 * FEET[n].L, FEET[n].lane], FEET[n].angle[lo] - 8, 8)}))
        list.push({key: 'stow', title: '收起', views: [
            {rect: [0, 0, 1, 1], cam: {target: [-5, 5, -10], dir: [-0.6, -0.75, 0.35], dist: 390}, objs, arrows,
             labels: [{text: '接着往同一个方向转\n过竖直向下，到长线', at: arrows[0].pts[16], dx: -170, dy: -30},
                      {text: '腿贴着侧面', at: fp('thumb', [X0, -0.6 * FEET.thumb.L, FEET.thumb.lane], 0), dx: 60, dy: 90}]},
        ], notes: [
            '把这一半拿起来，腿接着往同一个方向转（不是倒回去）：过竖直向下，咔哒到长线，腿贴着侧面。',
            '收起以后腿往下压不动，往上扳会咔哒往上走，那就是下次立起来的方向。整半平放在四个脚垫上。',
            '转起来应该一齿一齿清楚地咔哒；哪里卡住或者晃，看看铜螺母是不是和齿中间的平台平齐。右半的 M3 螺丝转几圈后看看有没有松。',
        ]})
    }
    // 11: the trial: pushed about on the table, the half must not turn a leg on a tooth. A tip's friction turns its leg
    // the free way when the half slides along the leg's wall toward the wall's corner (foot +y)
    {
        const s = standing(hi)
        const way = (n, from, length) => { const d = fdir(n, [0, 1, 0]); return arrow(s.turn(from), s.turn([from[0] + length * d[0], from[1] + length * d[1], from[2]])) }
        const arrows = [way('top', [10, 20, 30], 60), way('thumb', [80, -10, 30], 60)]
        list.push({key: 'trial', title: '试装：推一推', views: [
            {rect: [0, 0, 1, 1], cam: {target: s.turn([40, 5, 5]), dir: [-0.5, -0.9, 0.95], dist: 500}, objs: s.objs, arrows,
             labels: [{text: '① 往前推（离开自己）：\n顶脚的腿最容易被推走一齿', at: arrows[0].pts[1], dx: 60, dy: -50},
                      {text: '② 沿拇指外侧壁往墙角推：\n拇指脚的腿', at: arrows[1].pts[1], dx: 120, dy: 110},
                      {text: '脚尖不包胶', at: s.tip('top'), dx: -110, dy: 40}, {text: '', at: s.tip('thumb'), to: 2}]},
        ], notes: [
            `两只脚都调到${about}（最容易被推走的一档），放在平常用的桌面或桌垫上，像打字时那样往各个方向推着滑，再用手掌压着脚旁边的壳边推：腿不应该动，记号还对着两条短线、两个圆点。`,
            '最容易被推走的是顶脚（往前推）和拇指脚（沿拇指外侧壁往墙角推）。走了一齿会更斜、会晃，转一整圈回来就好。',
            `脚尖不要包胶、不要贴防滑垫：PETG 脚尖（摩擦系数 0.3–0.5）压着边推最多约 0.13 N·m，不到爬一齿的 ${RATCHET.climb(0).toFixed(2)}–${RATCHET.climb(0.2).toFixed(2)} N·m；包了胶（约 0.8）会到约 0.31 N·m，${RATCHET.climb(0) < 0.31 ? '可能会走一齿' : '也勉强不走，但没有余量'}。`,
        ]})
    }
    return list.map((step, i) => ({...step, title: `第 ${i + 1} 步　${step.title}`}))
}

// the page's side: draws step i (its views, with their arrows, guide lines and labels) for a screenshot
const pageMain = () => {
    const G = window.GUIDE
    const decode = (s, Type) => { const b = atob(s), u = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); return new Type(u.buffer) }
    const geometries = {}
    const geometry = id => {
        if (geometries[id]) return geometries[id]
        const m = G.meshes[id], g = new THREE.BufferGeometry()
        g.setAttribute('position', new THREE.BufferAttribute(decode(m.p, Float32Array), 3))
        g.setAttribute('normal', new THREE.BufferAttribute(decode(m.n, Float32Array), 3))
        g.setIndex(new THREE.BufferAttribute(decode(m.i, Uint32Array), 1))
        return geometries[id] = {g, edges: new THREE.EdgesGeometry(g, 28)}
    }
    const renderer = new THREE.WebGLRenderer({canvas: document.getElementById('gl'), antialias: true, preserveDrawingBuffer: true})
    renderer.setPixelRatio(1)
    renderer.setSize(G.W, G.GL_H, false)
    renderer.outputEncoding = THREE.sRGBEncoding
    renderer.autoClear = false
    const svg = document.getElementById('svg'), NS = 'http://www.w3.org/2000/svg'
    const el = (tag, attrs, parent = svg) => { const e = document.createElementNS(NS, tag); Object.entries(attrs).forEach(([k, v]) => e.setAttribute(k, v)); parent.appendChild(e); return e }
    const text = (lines, x, y, size, anchor, parent) => {
        const t = el('text', {x, y, 'font-size': size, 'text-anchor': anchor, fill: '#202124'}, parent)
        lines.split('\n').forEach((line, i) => { const s = el('tspan', {x, dy: i ? size * 1.3 : 0}, t); s.textContent = line })
        return t
    }
    const arrowMesh = (pts, color, r) => {
        const V = pts.map(p => new THREE.Vector3(...p)), length = V.slice(1).reduce((s, p, i) => s + p.distanceTo(V[i]), 0)
        const head = Math.min(r * 7, length * 0.45)
        const end = V[V.length - 1], dir = end.clone().sub(V[V.length - 2]).normalize(), shaftEnd = end.clone().addScaledVector(dir, -head * 0.8)
        const path = [...V.slice(0, -1), shaftEnd]
        const curve = path.length > 2 ? new THREE.CatmullRomCurve3(path) : new THREE.LineCurve3(path[0], path[1])
        const mat = new THREE.MeshBasicMaterial({color, depthTest: false})
        const group = new THREE.Group()
        group.add(new THREE.Mesh(new THREE.TubeGeometry(curve, Math.max(8, path.length * 4), r, 12, false), mat))
        const cone = new THREE.Mesh(new THREE.ConeGeometry(r * 2.6, head, 20), mat)
        cone.position.copy(end.clone().addScaledVector(dir, -head / 2))
        cone.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir)
        group.add(cone)
        group.renderOrder = 10
        group.traverse(m => { m.renderOrder = 10 })
        return group
    }
    window.show = async i => {
        await document.fonts.load('17px Guide', '中')
        await document.fonts.ready
        const step = G.steps[i]
        document.getElementById('title').textContent = step.title
        document.getElementById('notes').innerHTML = ''
        step.notes.forEach(line => { const d = document.createElement('div'); d.textContent = line; document.getElementById('notes').appendChild(d) })
        svg.innerHTML = ''
        renderer.setScissorTest(false)
        renderer.setClearColor(0xffffff, 1)
        renderer.clear()
        renderer.setScissorTest(true)
        for (const v of step.views) {
            const [fx, fy, fw, fh] = v.rect, px = Math.round(fx * G.W), py = Math.round(fy * G.GL_H), pw = Math.round(fw * G.W), ph = Math.round(fh * G.GL_H)
            const scene = new THREE.Scene(), objs = new THREE.Group()
            scene.add(objs)
            scene.add(new THREE.HemisphereLight(0xffffff, 0x8a9097, 0.8))
            for (const ob of v.objs) {
                const {g, edges} = geometry(ob.m), opacity = ob.o ?? 1, m4 = new THREE.Matrix4().fromArray(ob.t)
                const mesh = new THREE.Mesh(g, new THREE.MeshStandardMaterial({color: ob.c, roughness: 0.6, metalness: ob.metal || 0, side: THREE.DoubleSide,
                    transparent: opacity < 1, opacity, depthWrite: opacity >= 1, polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 1}))
                mesh.matrixAutoUpdate = false
                mesh.matrix.copy(m4)
                objs.add(mesh)
                if (ob.e !== false) {
                    const line = new THREE.LineSegments(edges, new THREE.LineBasicMaterial({color: 0x3c4043, transparent: true, opacity: opacity < 1 ? 0.18 : 0.55}))
                    line.matrixAutoUpdate = false
                    line.matrix.copy(m4)
                    objs.add(line)
                }
            }
            scene.updateMatrixWorld(true)
            const fov = v.cam.fov || 30, sphere = new THREE.Box3().setFromObject(objs).getBoundingSphere(new THREE.Sphere())
            const target = v.cam.target ? new THREE.Vector3(...v.cam.target) : sphere.center
            const aspect = pw / ph, half = a => Math.min(a, Math.atan(Math.tan(a) * aspect))
            const dist = v.cam.dist || sphere.radius / Math.sin(half(fov * Math.PI / 360)) * (v.cam.pad || 1)
            const camera = new THREE.PerspectiveCamera(fov, aspect, Math.max(1, dist / 100), dist * 10)
            camera.up.set(...(v.cam.up || [0, 0, 1]))
            camera.position.copy(target).addScaledVector(new THREE.Vector3(...v.cam.dir).normalize(), dist)
            camera.lookAt(target)
            camera.updateMatrixWorld()
            const key = new THREE.DirectionalLight(0xffffff, 0.7)
            key.position.copy(camera.position).add(new THREE.Vector3(0, 0, dist * 0.6))
            scene.add(key)
            for (const a of v.arrows || []) scene.add(arrowMesh(a.pts, G.arrow, dist / 260))
            for (const g of v.guides || []) {
                const line = new THREE.Line(new THREE.BufferGeometry().setFromPoints(g.map(p => new THREE.Vector3(...p))),
                    new THREE.LineDashedMaterial({color: 0x5f6368, dashSize: dist / 120, gapSize: dist / 180}))
                line.computeLineDistances()
                scene.add(line)
            }
            renderer.setViewport(px, G.GL_H - py - ph, pw, ph)
            renderer.setScissor(px, G.GL_H - py - ph, pw, ph)
            renderer.clear()
            renderer.render(scene, camera)
            const toPx = p => { const q = new THREE.Vector3(...p).project(camera); return [px + (q.x + 1) / 2 * pw, py + (1 - q.y) / 2 * ph] }
            if (v.frame) el('rect', {x: px + 1, y: py + 1, width: pw - 2, height: ph - 2, fill: 'none', stroke: '#9aa0a6', 'stroke-width': 1.5, rx: 6})
            // the caption on a white ground; the labels kept inside the view and off the caption
            let cap = null
            if (v.caption) {
                const g = el('g', {}), t = text(v.caption, px + 14, py + 30, 20, 'start', g), bb = t.getBBox()
                cap = {x: bb.x - 8, y: bb.y - 6, width: bb.width + 16, height: bb.height + 12}
                g.insertBefore(el('rect', {...cap, rx: 4, fill: '#ffffff', 'fill-opacity': 0.9}), t)
            }
            const near = (b, x, y) => [Math.max(b.x, Math.min(x, b.x + b.width)), Math.max(b.y, Math.min(y, b.y + b.height))]
            const boxes = []
            for (const [k, l] of (v.labels || []).entries()) {
                const [ax, ay] = toPx(l.at)
                el('circle', {cx: ax, cy: ay, r: 3.5, fill: '#202124'})
                if (l.to !== undefined) { // a second leader to an earlier label's box (its index in labels)
                    const [ex, ey] = near(boxes[l.to], ax, ay)
                    el('line', {x1: ax, y1: ay, x2: ex, y2: ey, stroke: '#202124', 'stroke-width': 1.3})
                    continue
                }
                const group = el('g', {})
                const t = text(l.text, ax + l.dx, ay + l.dy, 17, l.dx < -10 ? 'end' : l.dx > 10 ? 'start' : 'middle', group)
                const bb = t.getBBox(), pad = 6
                const b = {x: bb.x - pad, y: bb.y - pad, width: bb.width + 2 * pad, height: bb.height + 2 * pad}
                let sx = Math.max(0, px + 6 - b.x) || Math.min(0, px + pw - 6 - b.x - b.width)
                let sy = Math.max(0, py + 6 - b.y) || Math.min(0, py + ph - 6 - b.y - b.height)
                if (cap && b.x + sx < cap.x + cap.width && b.x + sx + b.width > cap.x && b.y + sy < cap.y + cap.height + 6) sy = cap.y + cap.height + 6 - b.y
                b.x += sx
                b.y += sy
                group.setAttribute('transform', `translate(${sx},${sy})`)
                group.insertBefore(el('rect', {x: bb.x - pad, y: bb.y - pad, width: b.width, height: b.height, rx: 5, fill: '#ffffff', 'fill-opacity': 0.92,
                    stroke: '#5f6368', 'stroke-width': 1}), t)
                boxes[k] = b
                const [ex, ey] = near(b, ax, ay)
                svg.insertBefore(el('line', {x1: ax, y1: ay, x2: ex, y2: ey, stroke: '#202124', 'stroke-width': 1.3}), group)
            }
            scene.traverse(m => { if (m.isMesh && m.parent && m.parent.renderOrder === 10) m.geometry.dispose() }) // the arrows'
        }
        return true
    }
}

// the Chrome DevTools protocol on a page: send(method, params), and the next event of a name
const devtools = async url => {
    const ws = new WebSocket(url)
    await new Promise((resolve, reject) => { ws.addEventListener('open', resolve, {once: true}); ws.addEventListener('error', reject, {once: true}) })
    let id = 0
    const pending = new Map(), waiting = new Map()
    ws.addEventListener('message', e => {
        const m = JSON.parse(e.data)
        if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id) }
        else if (m.method && waiting.has(m.method)) { waiting.get(m.method)(m.params); waiting.delete(m.method) }
    })
    const send = (method, params = {}) => new Promise((resolve, reject) => {
        const i = ++id
        pending.set(i, m => m.error ? reject(new Error(`${method}: ${m.error.message}`)) : resolve(m.result))
        ws.send(JSON.stringify({id: i, method, params}))
    })
    const next = method => new Promise(resolve => waiting.set(method, resolve))
    return {send, next, close: () => ws.close()}
}

const main = async () => {
    const file = process.argv[2]
    if (!file || !process.env.ERGOGEN || !process.env.THREE || !process.env.FONT || !process.env.CHROME) {
        throw new Error('usage: ERGOGEN=<ergogen> THREE=<three.min.js> FONT=<font> CHROME=<chrome> node guide.js <ErgoCai.ts> [--out <dir>]')
    }
    const res = await ergogenRun(file)
    const assembly = res.assemblies && res.assemblies.ergocai_right_tent_side
    if (!assembly) throw new Error(`${file}: no assembly ergocai_right_tent_side`)
    const {wasm, parts, block, leg} = await build()
    const {Manifold, Mesh} = wasm
    // the assembly puts the feet where side.js has them (to the 0.01 mm the config gives the thumb foot's solved place in)
    for (const n of Object.keys(FEET)) {
        const p = assembly.parts.find(q => q.name === `tent-side-block-${n}`)
        const dr = ((p.r - FEET[n].turn) % 360 + 540) % 360 - 180
        if (Math.hypot(p.x - FEET[n].O[0], p.y - FEET[n].O[1]) > 0.005 || Math.abs(dr) > 1e-6) throw new Error(`the assembly's ${p.name} is not where side.js has it`)
    }
    // the case's layers, from their binary STL
    const fromStl = buf => {
        const view = new DataView(buf.buffer, buf.byteOffset, buf.byteLength), n = view.getUint32(80, true)
        const verts = [], index = new Map(), tris = new Uint32Array(3 * n)
        for (let i = 0; i < n; i++) for (let k = 0; k < 3; k++) {
            const p = 84 + 50 * i + 12 + 12 * k, v = [0, 1, 2].map(j => view.getFloat32(p + 4 * j, true)), key = v.join(',')
            if (!index.has(key)) { index.set(key, verts.length / 3); verts.push(...v) }
            tris[3 * i + k] = index.get(key)
        }
        return new Manifold(new Mesh({numProp: 3, vertProperties: new Float32Array(verts), triVerts: tris}))
    }
    const solids = {}
    for (const l of assembly.layers) solids[l.name] = fromStl(Buffer.from(res.cases[l.name].stl))
    // stand-ins for the rest: the insert (4.2 across its knurls), a bumper's dome (flat face at z 0), a soldering iron,
    // the table; the small parts along x, as the feet have them
    const alongX = solid => solid.rotate([0, 90, 0])
    const zp = FEET.top.zp
    const insert = Manifold.union([Manifold.cylinder(3, 2.0, 2.0, 48), Manifold.cylinder(0.8, 2.1, 2.1, 48).translate([0, 0, 0.35]),
        Manifold.cylinder(0.8, 2.1, 2.1, 48).translate([0, 0, 1.85])]).subtract(Manifold.cylinder(3.2, 1.25, 1.25, 32).translate([0, 0, -0.1]))
    solids.insert = alongX(insert)
    solids['insert-cut'] = solids.insert.trimByPlane([0, 1, 0], 0)
    const rd = ((BUMPER.d / 2) ** 2 + BUMPER.h ** 2) / (2 * BUMPER.h)
    solids.bumper = Manifold.sphere(rd, 96).translate([0, 0, rd - BUMPER.h]).intersect(Manifold.cube([20, 20, 10], true).translate([0, 0, -5]))
    solids.iron = Manifold.union([Manifold.cylinder(4, 0.7, 2.8, 32), Manifold.cylinder(30, 2.8, 2.8, 32).translate([0, 0, 4]), Manifold.cylinder(40, 6, 6, 32).translate([0, 0, 34])])
    solids.table = Manifold.cube([360, 300, 4], true).translate([0, 0, 2])
    for (const [n, p] of Object.entries(parts)) {
        solids[`block-${n}`] = p.block
        solids[`leg-${n}`] = p.leg
        solids[`m2s-${n}`] = p.screws
        solids[`m2n-${n}`] = p.nuts
    }
    // the block and the leg as printed (the right half's), and the block cut through its pivot
    solids.block = block
    solids.leg = leg
    solids['block-cut'] = block.trimByPlane([0, 1, 0], 0)
    // the axle (both feet's, in the foot's frame): the sleeve and the washer as side.js has them; the screw with its
    // head a dome (ISO 7380's button head, side.js's cylinder for the checks) and its hex socket, half the head deep
    solids.sleeve = parts.top.sleeve
    solids.washer = parts.top.washer
    {
        const under = HEAD - AXLE.washerH, a = AXLE.head / 2, rd = (a * a + AXLE.k * AXLE.k) / (2 * AXLE.k), hex = AXLE.hex / 2 / Math.cos(Math.PI / 6)
        const dome = Manifold.sphere(rd, 96).translate([under - AXLE.k + rd, 0, zp]).trimByPlane([-1, 0, 0], -under)
        const thread = alongX(Manifold.cylinder(AXLE.screw + 0.01, AXLE.thread / 2 - 0.05, AXLE.thread / 2 - 0.05, 32)).translate([under - 0.01, 0, zp])
        solids.screw = dome.add(thread).subtract(alongX(Manifold.cylinder(AXLE.k / 2 + 0.01, hex, hex, 6)).translate([under - AXLE.k - 0.01, 0, zp]))
    }
    // the spring as a coil from x0 to x1 round the axis: its wire, its
    // turns (its solid length over the wire), a closed turn at each end, the others evenly spread over the rest; drawn
    // seated (from the washer to the leg's counterbore's floor) and free, out from where the washer is
    const coil = (x0, x1) => {
        const d = SPRING.wire, rm = (SPRING.od - d) / 2, turns = SPRING.solid / d, pitch = (x1 - x0 - 3 * d) / (turns - 2)
        const rise = u => u < 1 ? d * u : u > turns - 1 ? d + (turns - 2) * pitch + d * (u - turns + 1) : d + pitch * (u - 1)
        const steps = Math.ceil(turns * 24)
        const pts = Array.from({length: steps + 1}, (_, i) => {
            const u = turns * i / steps, a = 2 * Math.PI * u
            return [x0 + d / 2 + rise(u), rm * Math.cos(a), zp + rm * Math.sin(a)]
        })
        const ball = Manifold.sphere(d / 2, 12)
        return Manifold.union(pts.slice(1).map((q, i) => Manifold.hull([ball.translate(pts[i]), ball.translate(q)])))
    }
    solids.spring = coil(HEAD, FLOOR)
    solids['spring-free'] = coil(HEAD, HEAD + SPRING.free)
    // the top foot cut through its pivot, square to its wall (step 6's section): the case's layers in the half's frame,
    // the parts in the foot's; the side toward the wall's corner kept
    const ey = FEET.top.ey, cutAt = ey[0] * FEET.top.O[0] + ey[1] * FEET.top.O[1]
    for (const l of assembly.layers) solids[`cut-${l.name}`] = solids[l.name].trimByPlane([ey[0], ey[1], 0], cutAt)
    const keep = solid => solid.trimByPlane([0, 1, 0], 0)
    Object.assign(solids, {'cut-block': keep(parts.top.block), 'cut-leg': keep(parts.top.leg), 'cut-sleeve': keep(solids.sleeve), 'cut-washer': keep(solids.washer), 'cut-screw': keep(solids.screw),
                           'cut-spring': keep(solids.spring), 'cut-insert': keep(solids.insert.translate([SEAT, 0, zp]))})
    // one of each M2 part, for the parts list
    solids.m2s = parts.top.screws.decompose().sort((a, b) => a.boundingBox().min[1] - b.boundingBox().min[1])[0]
    solids.m2n = parts.top.nuts.decompose()[0]
    const bumpers = assembly.parts.filter(p => /bumper/.test(p.name))
    const layers = assembly.layers

    const list = steps({layers, bumpers, solids})
    const used = new Set(list.flatMap(s => s.views.flatMap(v => v.objs.map(x => x.m))))
    const b64 = a => Buffer.from(a.buffer, a.byteOffset, a.byteLength).toString('base64')
    const meshes = {}
    for (const id of used) {
        const m = solids[id].calculateNormals(0, 30).getMesh(), k = m.numProp, count = m.vertProperties.length / k
        const p = new Float32Array(3 * count), q = new Float32Array(3 * count)
        for (let i = 0; i < count; i++) for (let j = 0; j < 3; j++) { p[3 * i + j] = m.vertProperties[k * i + j]; q[3 * i + j] = m.vertProperties[k * i + 3 + j] }
        meshes[id] = {p: b64(p), n: b64(q), i: b64(new Uint32Array(m.triVerts))}
    }
    const font = firstFace(fs.readFileSync(process.env.FONT)).toString('base64')
    const data = {W, H, GL_H, arrow: C.arrow, meshes, steps: list}
    const html = `<!doctype html><html><head><meta charset="utf-8"><style>
@font-face { font-family: Guide; src: url(data:font/ttf;base64,${font}) format('truetype') }
html, body { margin: 0; width: ${W}px; height: ${H}px; background: #fff; font-family: Guide, sans-serif; overflow: hidden }
#title { position: absolute; left: 28px; top: 18px; font-size: 30px; color: #202124 }
#gl { position: absolute; left: 0; top: ${TOP}px; width: ${W}px; height: ${GL_H}px }
#svg { position: absolute; left: 0; top: ${TOP}px; width: ${W}px; height: ${GL_H}px; font-family: Guide }
#notes { position: absolute; left: 28px; right: 28px; top: ${TOP + GL_H + 14}px; font-size: 19px; line-height: 1.6; color: #202124 }
#notes div::before { content: '• '; color: #5f6368 }
</style></head><body><div id="title"></div><canvas id="gl" width="${W}" height="${GL_H}"></canvas><svg id="svg" width="${W}" height="${GL_H}"></svg><div id="notes"></div>
<script>${fs.readFileSync(process.env.THREE, 'utf8')}</script>
<script>window.GUIDE = ${JSON.stringify(data)};(${pageMain.toString()})()</script></body></html>`
    const work = fs.mkdtempSync(path.join(os.tmpdir(), 'tent-side-guide-'))
    const page = path.join(work, 'guide.html')
    fs.writeFileSync(page, html)
    fs.mkdirSync(OUT, {recursive: true})
    const profile = path.join(work, 'profile')
    const chrome = spawn(process.env.CHROME, ['--headless=new', '--no-first-run', '--no-default-browser-check', `--user-data-dir=${profile}`,
        '--remote-debugging-address=127.0.0.1', '--remote-debugging-port=0', 'about:blank'], {stdio: 'ignore'})
    try {
        const portFile = path.join(profile, 'DevToolsActivePort')
        for (let i = 0; i < 200 && !(fs.existsSync(portFile) && fs.readFileSync(portFile, 'utf8').includes('\n')); i++) await new Promise(r => setTimeout(r, 100))
        const port = fs.readFileSync(portFile, 'utf8').split('\n')[0]
        const target = (await (await fetch(`http://127.0.0.1:${port}/json/list`)).json()).find(t => t.type === 'page')
        const cdp = await devtools(target.webSocketDebuggerUrl)
        await cdp.send('Page.enable')
        await cdp.send('Emulation.setDeviceMetricsOverride', {width: W, height: H, deviceScaleFactor: 1, mobile: false})
        const loaded = cdp.next('Page.loadEventFired')
        await cdp.send('Page.navigate', {url: `file://${page}`})
        await loaded
        for (let i = 0; i < list.length; i++) {
            const r = await cdp.send('Runtime.evaluate', {expression: `show(${i})`, awaitPromise: true, returnByValue: true})
            if (r.exceptionDetails) throw new Error(`step ${i + 1}: ${r.exceptionDetails.exception?.description || r.exceptionDetails.text}`)
            const shot = await cdp.send('Page.captureScreenshot', {format: 'png'})
            const name = `${String(i + 1).padStart(2, '0')}-${list[i].key}.png`
            fs.writeFileSync(path.join(OUT, name), Buffer.from(shot.data, 'base64'))
            list[i].png = name
            console.log(`${name}: ${list[i].title}`)
        }
        cdp.close()
    } finally {
        chrome.kill()
        await new Promise(r => setTimeout(r, 300))
        fs.rmSync(work, {recursive: true, force: true})
    }
    fs.writeFileSync(path.join(OUT, 'README.md'), readme(list))
}

// the guide's text: the parts to buy, and every step's picture and notes
const readme = list => `# 侧挂支脚的组装步骤

ErgoCai 每一半在拇指一侧装两个侧挂支脚：顶脚装在直侧壁上，拇指脚装在拇指外侧壁上。每只脚有三档：收起、${TILTS[0]}°、约 ${TILTS[1]}°（${TILT[TILTS[1]].toFixed(1)}°）。
腿装在单向棘轮上，像自行车的飞轮：只往一个方向转，一齿 ${360 / TEETH}° 咔哒咔哒地走；桌面顶脚尖的方向正好被齿挡住。调角度、收起都不用拧螺丝，也不用拉。
右半的两只脚用同一种块 \`block\` 和同一种腿 \`leg\`，左半用它们的镜像 \`block-left\`、\`leg-left\`（锯齿的方向也是反的，左右不能混用）。图里是右半；左半是镜像，步骤一样。

## 零件（一副键盘，两半）

| 零件 | 数量 | 规格 | 哪里买（举例） |
|---|---|---|---|
| 块 \`block\`（右半）、\`block-left\`（左半） | 各 2 | PETG 打印，背面朝下，不用支撑 | 这个目录里的 STL |
| 腿 \`leg\`（右半）、\`leg-left\`（左半） | 各 2 | PETG 打印，外侧面朝下，不用支撑 | 这个目录里的 STL |
| 圆柱套管（两头光孔，不带螺纹），黄铜镀镍 | 4 | 外径 ${AXLE.d}，内孔 ${AXLE.bore}，长 ${AXLE.length} | [DREMEC 316/3.2X09（TME）](https://www.tme.eu/en/details/dr316_3.2x9/metal-spacers/dremec/316-3-2x09/) |
| M3 大垫圈 DIN 9021 / ISO 7093-1，钢镀锌 | 4 | 内径 ${AXLE.bore}，外径 ${AXLE.washer}，厚 ${AXLE.washerH} | [Bossard 1269976（TME）](https://www.tme.eu/en/details/b3_bn729/washers/bossard/1269976/) |
| M3 圆头内六角螺丝 ISO 7380-1，不锈钢 A2 | 4 | M3×${AXLE.screw}，头 Ø${AXLE.head}×${AXLE.k}，${AXLE.hex} mm 内六角 | [KRAFTBERG M3X12/ISO7380-1-A2（TME）](https://www.tme.eu/en/details/m3x12_iso7380-1-a2/bolts/kraftberg/) |
| 压缩弹簧，琴钢丝，两端并紧磨平 | 4 | 线径 ${SPRING.wire}，外径 ${SPRING.od}，内径 ${SPRING.id}，自由长 ${SPRING.free}，${SPRING.rate} N/mm | [Century Spring 76025CS](https://www.centuryspring.com/shop/76025cs) |
| M3 热熔铜螺母，短款 | 4 | 长 3，外径约 4.2（块上的孔 Ø4.0、深 3.4） | [CNC Kitchen M3×3 Short](https://cnckitchen.store/products/heat-set-insert-m3-x-3-short-version-100-pieces) |
| M2×10 沉头螺丝 DIN 965 / ISO 7046 | 8 | 头 Ø3.8 | [Bossard 1536850（TME）](https://www.tme.eu/en/details/b2x10_bn3333/bolts/bossard/1536850/) |
| M2 六角螺母 DIN 934 / ISO 4032 | 8 | 对边 4.0，厚 1.6 | [Bossard 1195069（TME）](https://www.tme.eu/en/details/b2_bn504/nuts/bossard/1195069/) |
| 硅胶脚垫 | 8（外侧 4 个是折叠腿那套原有的，内侧 4 个新加） | Ø8×2.5 | 3M Bumpon [SJ5302](https://www.digikey.com/en/products/detail/3m/SJ5302/2345107)（Ø7.92×2.16，倾角差约 0.1°）也行 |
| switchplate \`right_switchplate_tent_side\`、\`left_switchplate_tent_side\` | 各 1 | 5 mm 亚克力，激光切割（多了 T 形槽和小凸台），换掉 \`right_switchplate\`、\`left_switchplate\`（右半装侧面轨迹球模块时用 \`right_switchplate_side_tent_side\`，换掉 \`right_switchplate_side\`） | ErgoCai.ts 里的外壳 |

都是标准件，按“规格”一列在别处买也行。套管的长度定了弹簧压多紧：每长 1 mm 弹簧就松 ${SPRING.rate.toFixed(1)} N，短 1 mm 就紧 ${SPRING.rate.toFixed(1)} N，所以要正好 ${AXLE.length} mm 的；螺丝长了会顶出块的背面，短了吃不住螺纹。弹簧要套得上 Ø${AXLE.d} 的套管、放得进腿上 Ø${LEG.bore} 的沉孔，装好时（长 ${RATCHET.seated.toFixed(1)}）约 ${RATCHET.F1.toFixed(0)} N，爬过一齿时（长 ${RATCHET.lifted.toFixed(1)}）约 ${RATCHET.F2.toFixed(0)} N，而且压到 ${RATCHET.lifted.toFixed(1)} 还没压死：软了推键盘时腿容易被推走一齿，硬了转腿费劲。

${list.map(s => `## ${s.title}

![${s.title}](${s.png})

${s.notes.map(n => `- ${n}`).join('\n')}
`).join('\n')}
## 重新生成这些图

图是 \`guide.js\` 用 \`side.js\` 的零件和 ErgoCai.ts 的外壳、装配体画的，零件或配置改了以后重新运行：

\`\`\`
MANIFOLD=<装了 manifold-3d 的 node_modules> ERGOGEN=<ergogen 目录> THREE=<three.min.js（r149）> \\
FONT=<有中文的字体：TTF、OTF 或 TTC> CHROME=<chrome 或 chrome-headless-shell> node guide.js <ErgoCai.ts>
\`\`\`
`

if (require.main === module) main().catch(e => { console.error(e); process.exit(1) })
