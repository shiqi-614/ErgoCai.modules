// The printed parts' generators run again and checked against what they made before (test/generators.json: the
// sha256 of each file a run writes and of what it prints, its folder's name taken out). Each run writes into a
// temporary folder of its own, so nothing in the repository changes. The runs: each generator as its package.json or
// its header has it make its committed files, with its STEP too; cup.js in its other styles and fixes, and with a
// 25 mm ball in its cartridge; and side.js's exports, which guide.js reads. The STEP files (and cup.js's glTF) that
// ErgoCaiLib has copies of (3dmodels/) are named as they are there: a STEP file's name is in it.
//
// usage: node test/generators.js [--save]
//   --save: write test/generators.json from this run, after a change that is meant to change what they make
//   manifold-3d 3.5.5, where the generators look for it (npm install in each generator's folder, or MANIFOLD=<a
//   node_modules folder that has it>): their package.json files take ^3.5.5, and another version can mesh differently;
//   ERGOCAI_LIB=<ErgoCaiLib> for cartridge.js, which reads the mount's footprint (the files were recorded with
//   ErgoCaiLib main 60aadea)
const fs = require('fs')
const os = require('os')
const path = require('path')
const crypto = require('crypto')
const {spawnSync} = require('child_process')

const ROOT = path.join(__dirname, '..')
const RECORD = path.join(__dirname, 'generators.json')
const sha256 = data => crypto.createHash('sha256').update(data).digest('hex')

const cup = (model, ...args) => ['trackball/PMW3610-pogo/cup/cup.js', ...args, '--out', '{out}/cup.stl', '--sections', '{out}/sections.svg',
                                 '--parts', '{out}/parts.md', '--step', `{out}/${model}.step`, '--glb', `{out}/${model}.glb`]
const RUNS = {
    tent: ['tent/tent.js', '--out', '{out}', '--glb'],
    retainer: ['joystick/Alpsalpine-pogo/retainer/retainer.js', '--out', '{out}/retainer.stl', '--base-out', '{out}/base.stl',
               '--glb', '{out}/retainer.glb', '--step', '{out}/retainer.step'],
    side: ['tent-side/side.js', '--out', '{out}', '--glb'],
    'cup round tabs': cup('cup'),
    'cup round screws': cup('cup', '--fix', 'screws'),
    'cup petals screws': cup('cup', '--fix', 'screws', '--style', 'petals'),
    'cup seat screws': cup('cup', '--fix', 'screws', '--style', 'seat'),
    'cup seat cartridge': cup('TrackballCup_PMW3610-pogo', '--fix', 'cartridge', '--style', 'seat', '--support', '2', '--ball', '20'),
    'cup seat cartridge, 25 mm ball': cup('cup', '--fix', 'cartridge', '--style', 'seat'),
    'cup seat case': cup('TrackballCup_PMW3610', '--fix', 'case', '--style', 'seat', '--support', '2', '--ball', '20'),
    cartridge: ['trackball/PMW3610-side-pogo/cartridge/cartridge.js', '--out', '{out}/frame.stl', '--base-out', '{out}/base.stl',
                '--glb', '{out}/cartridge.glb', '--step', '{out}/TrackballCartridge_PMW3610-side-pogo.step', '--way'],
}

// a run in its generator's folder: {stdout, <file>: sha256}
const run = (name, [script, ...args]) => {
    const out = fs.mkdtempSync(path.join(os.tmpdir(), 'generators-'))
    try {
        const r = spawnSync(process.execPath, [path.join(ROOT, script), ...args.map(a => a.replace('{out}', out))],
                            {cwd: path.join(ROOT, path.dirname(script)), encoding: 'utf8', maxBuffer: 1 << 26})
        if (r.status !== 0) throw new Error(`${name}: ${script} failed (${r.status}):\n${r.stderr}`)
        const hashes = {stdout: sha256(r.stdout.split(out).join('{out}'))}
        for (const file of fs.readdirSync(out).sort()) hashes[file] = sha256(fs.readFileSync(path.join(out, file)))
        return hashes
    } finally {
        fs.rmSync(out, {recursive: true, force: true})
    }
}

// side.js's exports as guide.js reads them: the numbers, the solved feet, and their functions at the feet's angles
// and the tilts
const sideExports = () => {
    const side = require(path.join(ROOT, 'tent-side', 'side.js'))
    const FEET = Object.fromEntries(Object.entries(side.FEET).map(([name, foot]) =>
        [name, {...foot, tip: Object.values(foot.angle).map(foot.tip), over: side.TILTS.map(foot.over)}]))
    return {'exports.json': sha256(JSON.stringify({...side, FEET, Z0: side.TILTS.map(side.Z0),
                                                   climb: [0, 0.2, 0.3].map(side.RATCHET.climb)}))}
}

const got = {}
for (const [name, argv] of Object.entries(RUNS)) got[name] = run(name, argv)
got['side exports'] = sideExports()
if (process.argv.includes('--save')) {
    fs.writeFileSync(RECORD, JSON.stringify(got, null, 1) + '\n')
    console.log(`${path.relative(ROOT, RECORD)}: ${Object.keys(got).length} runs`)
} else {
    const want = JSON.parse(fs.readFileSync(RECORD, 'utf8'))
    let differ = 0
    for (const name of new Set([...Object.keys(want), ...Object.keys(got)])) {
        const w = want[name] || {}, g = got[name] || {}
        const files = [...new Set([...Object.keys(w), ...Object.keys(g)])]
        const bad = files.filter(f => w[f] !== g[f]).map(f => `${f} ${!g[f] ? 'not made' : !w[f] ? 'new' : 'differs'}`)
        console.log(`${name}: ${bad.length ? bad.join(', ') : `${files.length} the same`}`)
        differ += bad.length
    }
    process.exit(differ ? 1 : 0)
}
