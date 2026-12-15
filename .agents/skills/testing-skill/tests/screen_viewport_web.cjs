// Run the distributed Emscripten library with deterministic navigator and canvas inputs.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const library = {};
const box = { left: 0, top: 0, width: 400, height: 800, right: 400, bottom: 800 };
const edges = { paddingLeft: '0px', paddingTop: '60px', paddingRight: '0px', paddingBottom: '32px' };
const context = {
  mergeInto: Object.assign, LibraryManager: { library }, HEAPF32: new Float32Array(6),
  document: {
    body: { appendChild(element) { element.isConnected = true; } },
    createElement() { return { style: {}, setAttribute() {} }; }
  },
  window: { innerWidth: 400, innerHeight: 800, getComputedStyle: () => edges },
  Module: { canvas: { getBoundingClientRect: () => box } }
};
const source = path.resolve(__dirname, '../../../../unity-ui-skill/assets/ScreenViewport.jslib');
vm.runInNewContext(fs.readFileSync(source, 'utf8'), context, { filename: source });
for (const [name, navigator, expected] of [
  ['touch PC', { platform: 'Win32', maxTouchPoints: 10 }, 0],
  ['Mac', { platform: 'MacIntel', userAgent: 'Macintosh', maxTouchPoints: 0 }, 0],
  ['iPad desktop mode', { platform: 'MacIntel', maxTouchPoints: 5 }, 1],
  ['iPhone', { userAgent: 'Mozilla/5.0 (iPhone; CPU iPhone OS)' }, 1],
  ['iPad', { userAgent: 'Mozilla/5.0 (iPad; CPU OS)' }, 1],
  ['Android tablet', { userAgentData: { mobile: false, platform: 'Android' } }, 1],
  ['Android phone', { userAgent: 'Mozilla/5.0 (Linux; Android 15)' }, 1],
  ['mobile hint', { userAgentData: { mobile: true } }, 1],
  ['unknown', {}, 0]
]) {
  context.navigator = navigator;
  assert.equal(library.QinMobileBrowser(), expected, name);
}
function check(expected) {
  library.QinCanvasInsets(4);
  assert.deepEqual(context.HEAPF32.slice(1, 5), Float32Array.from(expected));
}
check([0, 32 / 800, 0, 60 / 800]);
Object.assign(box, { top: 60, height: 708, bottom: 768 });
check([0, 0, 0, 0]);
Object.assign(box, { top: 20, height: 780, bottom: 800 });
check([0, 32 / 780, 0, 40 / 780]);
Object.assign(edges, { paddingTop: '0px', paddingBottom: '0px', paddingLeft: '24px' });
check([24 / 400, 0, 0, 0]);
Object.assign(edges, { paddingLeft: '0px', paddingRight: '24px' });
check([0, 0, 24 / 400, 0]);
box.width = 0;
check([0, 0, 0, 0]);
console.log('Passed 9 browser identities and 6 canvas placements');
