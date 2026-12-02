// Acceptance-side verifier. These small finite instances fit in exact JS integers.
// The implementations use different counting or reconstruction methods from the worker.
// The case parameters themselves must match the worker: a project and a case number fix one instance.
import catalog from "./catalog.json" with { type: "json" };

// Enumerated spaces are visited in a mixed order. A prime larger than every space makes
// case -> case * ORDER % size a bijection, as in the worker.
const ORDER = 1000003;
const mixed = (index, size) => (index * ORDER) % size;

// Park-Miller minimal standard generator, seeded by the case number as in the worker.
function* draws(index) {
  let state = ((index + 1) * 2654435761) % 2147483647;
  for (;;) {
    state = (state * 48271) % 2147483647;
    yield state;
  }
}

const UNSOLVED_CASES = 8 * 101 * 101 * 11;

function unsolved(index) {
  let k = mixed(index, UNSOLVED_CASES);
  const n = 9 + k % 8;
  k = Math.floor(k / 8);
  const amplitudeOffset = k % 101;
  k = Math.floor(k / 101);
  const qOffset = k % 101;
  const missingOffset = Math.floor(k / 101);
  const pairs = [];
  for (let cell = 0; cell < n * n; cell++) {
    const i = Math.floor(cell / n);
    const j = cell % n;
    if (i === j) continue;
    const tag = (i * (29 + 7 * j) + 17 * j + amplitudeOffset) % 101;
    const hasAmplitude = tag % 5 !== 0;
    const hasQ = (i + 2 * j + missingOffset) % 11 !== 0;
    const significant = hasQ && (i * (53 + 11 * j) + 31 * j + qOffset) % 101 < 50;
    pairs.push({ hasAmplitude, zero: tag % 9 === 4, hasQ, significant });
  }
  const observed = pairs.filter(p => p.hasAmplitude);
  return {
    matrix: { sites: n, amplitude_offset: amplitudeOffset, q_offset: qOffset, missing_q_offset: missingOffset },
    ordered_pairs: pairs.length,
    observed_amplitude: observed.length,
    zero_amplitude: observed.filter(p => p.zero).length,
    jointly_observed: observed.filter(p => p.hasQ).length,
    joint_significant: observed.filter(p => p.significant).length,
    significant_without_amplitude: pairs.filter(p => !p.hasAmplitude && p.significant).length,
  };
}

const THEORY_SECOND = [-6, -5, -4, -3, -2, -1, 1, 2, 3, 4, 5, 6];
const THEORY_CASES = 8 * 6 * THEORY_SECOND.length * 4;

function theory(index) {
  let k = mixed(index, THEORY_CASES);
  const width = 1 + k % 4;
  k = Math.floor(k / 4);
  const second = THEORY_SECOND[k % THEORY_SECOND.length];
  k = Math.floor(k / THEORY_SECOND.length);
  const first = 1 + k % 6;
  const radius = 6 + Math.floor(k / 6);
  const outputs = [];
  for (let a = -radius; a <= radius; a++) {
    for (let b = -radius; b <= radius; b++) {
      outputs.push([first, second].map(u => Math.floor(u * (a + b * u) / width)));
    }
  }
  let firstPairs = 0;
  let jointPairs = 0;
  let largest = 1;
  for (let i = 0; i < outputs.length; i++) {
    let alsoInClass = 0;
    for (let j = i + 1; j < outputs.length; j++) {
      if (outputs[i][0] !== outputs[j][0]) continue;
      firstPairs++;
      if (outputs[i][1] === outputs[j][1]) alsoInClass++;
    }
    jointPairs += alsoInClass;
    largest = Math.max(largest, alsoInClass + 1);
  }
  return { inputs: [first, second], bin_width: width, models: outputs.length, first_pairs: firstPairs,
    joint_pairs: jointPairs, largest_joint_class: largest };
}

const LEAN_USED = [0b11111111, 0b01101001, 0b00001111, 0b01111110];
const popcount = x => {
  let count = 0;
  for (; x; x &= x - 1) count++;
  return count;
};
const LEAN_SETS = Array.from({ length: 256 }, (_, m) => m)
  .filter(m => popcount(m) >= 3 && popcount(m) <= 7 && !LEAN_USED.includes(m));
const LEAN_MASKS = [];
for (let a = 1; a < 8; a++) {
  for (let b = 1; b < 8; b++) if (b !== a && b < (a ^ b)) LEAN_MASKS.push([a, b]);
}
const LEAN_CASES = LEAN_SETS.length * LEAN_MASKS.length;

function leanneuro(index) {
  const k = mixed(index, LEAN_CASES);
  const members = LEAN_SETS[Math.floor(k / LEAN_MASKS.length)];
  const masks = LEAN_MASKS[k % LEAN_MASKS.length];
  const states = [0, 1, 2, 3, 4, 5, 6, 7].filter(state => (members >> state) & 1);
  const firstCounts = [0, 0];
  const fibers = [[], [], [], []];
  for (const state of states) {
    const [a, b] = masks.map(mask => {
      const bits = mask & state;
      return (bits ^ (bits >> 1) ^ (bits >> 2)) & 1;
    });
    firstCounts[a]++;
    fibers[2 * a + b].push(state);
  }
  const pairCount = sizes => sizes.reduce((n, size) => n + size * (size - 1) / 2, 0);
  const collisions = fibers.filter(items => items.length > 1).sort((a, b) => a[0] - b[0]);
  return {
    state_set: states, masks: [...masks],
    states: states.length, first_pairs: pairCount(firstCounts), joint_pairs: pairCount(fibers.map(f => f.length)),
    exact_decoder_exists: Number(collisions.length === 0),
    first_counterexample: collisions.length ? collisions[0].slice(0, 2) : [],
  };
}

const NEUROCORE_CYCLE = 1224;
const NEUROCORE_CASES = 4 * NEUROCORE_CYCLE;

function neurocore(index) {
  const seed = index % NEUROCORE_CYCLE;
  const cycle = Math.floor(index / NEUROCORE_CYCLE);
  const results = { train_overlap: [0,0,0,0], validation_only: [0,0,0,0], unseen: [0,0,0,0] };
  for (let p = 0; p < 24; p++) {
    const label = (5 * p + seed) % 24;
    const group = label < 9 ? results.train_overlap : label < 15 ? results.validation_only : results.unseen;
    const windows = 16 + cycle + (p + seed) % 9;
    group[0]++;
    group[1] += windows;
    for (let w = 0; w < windows; w++) {
      const truth = (p + w + Math.floor(seed / 4)) % 2;
      const signal = (2 * truth - 1) * (1 + (p + 3 * w + seed) % 4);
      // Since each template value squares to 1, the noiseless dot product is 32 times the offset.
      let score = 32 * (signal + (7 * p + 3 * seed) % 9 - 4);
      for (let t = 0; t < 32; t++) {
        const noise = (19 * p + 7 * w + 13 * t + seed * (t % 5 + 1)) % 17 - 8;
        score += t % 4 < 2 ? noise : -noise;
      }
      if (score > 16 || score < -16) {
        group[2]++;
        if (Number(score > 0) === truth) group[3]++;
      }
    }
  }
  return results;
}

const MONTAGE = ["Fz", "Cz", "Pz", "Oz", "C3", "C4", "P3", "P4", "VEOG", "HEOG"];
const RESOURCES_CASES = 8192;

function resources(index) {
  // At 80 Hz the two square templates have zero cross-product and self-product 32.
  // After dividing out the recorded unit, their projections equal the input coefficients.
  const draw = draws(index);
  const next = () => draw.next().value;
  const m1 = next() % 8;
  next(); // The sidecar's row order: rows are matched by name, so it cannot change the result.
  const retained = [];
  const excluded = { non_eeg: 0, bad: 0, unknown: 0 };
  for (const [i, name] of MONTAGE.entries()) {
    const quality = next() % 7;
    next(); // The recorded unit is divided out again.
    const ten = next() % 7 - 3;
    const five = next() % 5 - 2;
    if (name.endsWith("EOG")) excluded.non_eeg++;
    else if (quality < 2) excluded[quality === 0 ? "bad" : "unknown"]++;
    else retained.push([name, i === m1 ? "M1" : "FCz", ten, five]);
  }
  return { retained, excluded };
}

const DISTRIBUTED_PLANS = [];
for (let side = 9; side <= 16; side++) {
  for (let shards = 3; shards <= 8; shards++) {
    for (const strength of [1, -1, 2, -2, 3, -3]) {
      for (let faulty = 0; faulty <= shards; faulty++) DISTRIBUTED_PLANS.push([side, shards, strength, faulty]);
    }
  }
}

function distributed(index) {
  const [side, shardCount, u, faulty] = DISTRIBUTED_PLANS[mixed(index, DISTRIBUTED_PLANS.length)];
  const predictions = [];
  for (let i = 0; i < side * side; i++) {
    predictions.push(u * (Math.floor(i / side) - 1 + u * (i % side - 1)));
  }
  let within = 0;
  let cross = 0;
  for (let i = 0; i < predictions.length; i++) {
    for (let j = i + 1; j < predictions.length; j++) {
      if (predictions[i] !== predictions[j]) continue;
      if (i % shardCount === j % shardCount) within++;
      else cross++;
    }
  }
  // A repeated worker ID or a perturbed bin each requires one further independent report.
  return {
    strength: u, shards: shardCount, extra_replicas: faulty, models: predictions.length,
    within_shard_pairs: within, cross_shard_pairs: cross, all_pairs: within + cross,
  };
}

// Count the outcomes at least as far from n/2 as the observed count, over all 2^n outcomes.
function signTest(n, positive) {
  const extreme = Math.abs(2 * positive - n);
  let total = 0;
  let numerator = 0;
  let ways = 1;
  for (let k = 0; k <= n; k++) {
    if (Math.abs(2 * k - n) >= extreme) numerator += ways;
    total += ways;
    ways = ways * (n - k) / (k + 1);
  }
  return [numerator, total];
}

function halfUp(numerator, total, scale) {
  const scaled = numerator * scale;
  return Math.floor(scaled / total) + Number(2 * (scaled % total) >= total);
}

const OPENRI_PLANS = [];
for (let n = 18; n <= 33; n++) {
  for (let positive = 0; positive <= Math.floor(n / 2); positive++) {
    const [numerator, total] = signTest(n, positive);
    for (const digits of [2, 3, 4]) {
      const scale = 10 ** digits;
      const rounded = halfUp(numerator, total, scale);
      for (const shift of [0, 1, -1]) {
        if (rounded + shift >= 0 && rounded + shift <= scale) OPENRI_PLANS.push([n, positive, digits, shift]);
      }
    }
  }
}

function openri(index) {
  const [n, positive, digits, shift] = OPENRI_PLANS[mixed(index, OPENRI_PLANS.length)];
  let [numerator, total] = signTest(n, positive);
  const scale = 10 ** digits;
  const rounded = halfUp(numerator, total, scale);
  const reported = rounded + shift;
  const display = k => Math.floor(k / scale) + "." + String(k % scale).padStart(digits, "0");
  // Every denominator is a power of two.
  while (total > 1 && numerator % 2 === 0) {
    total /= 2;
    numerator /= 2;
  }
  return {
    n, positive, exact_numerator: numerator, exact_denominator: total, reported: display(reported),
    recomputed: display(rounded), needs_review: Number(rounded !== reported),
  };
}

function engram(seed) {
  const size = 8 + seed % 9;
  const cutoffs = [11 + Math.floor(seed / 8) % 4, 9 + seed % 5,
    6 + Math.floor(seed / 5) % 4, 6 + Math.floor(seed / 17) % 8];
  const counts = [0, 0, 0, 0];
  // Compute all four independent cohorts in one uninterrupted pass. The worker
  // instead restores a prediction checkpoint before calculating the latter two.
  for (let item = 0; item < 8; item++) {
    for (let p = 0; p < 4 * size; p++) {
      const group = Math.floor(p / size);
      const jitter = ((p + 1) * (item + 3) + seed) % 23;
      if ((11 * p + 7 * item + 3 * seed + jitter) % 19 < cutoffs[group]) counts[group]++;
    }
  }
  const rank = (a, b) => ["retrieval", "tie", "restudy"][Math.sign(a - b) + 1];
  return { attempts_per_arm: size * 8, early_hits: counts.slice(0, 2), prediction: rank(counts[0], counts[1]),
    delayed_hits: counts.slice(2), delayed_winner: rank(counts[2], counts[3]) };
}

const verifiers = new Map(Object.entries({ unsolved, theory, leanneuro, neurocore, resources, distributed, openri, engram }));
// How many distinct cases each generator defines. engram is retired and keeps the 256 cases of 2026-11-30.1.
export const cases = new Map(Object.entries({
  unsolved: UNSOLVED_CASES, theory: THEORY_CASES, leanneuro: LEAN_CASES, neurocore: NEUROCORE_CASES,
  resources: RESOURCES_CASES, distributed: DISTRIBUTED_PLANS.length, openri: OPENRI_PLANS.length, engram: 256,
}));
// The catalogue fixes each project's block of cases for its version; the worker reads the same fields.
const blocks = new Map(catalog.projects.map(p => [p.id, { first: p.first_seed, seeds: p.seeds }]));

// Any case of a project's space, whether or not a catalogue version serves it.
export function caseResult(project, index) {
  if (!verifiers.has(project)) throw new RangeError("unknown project");
  if (!Number.isInteger(index) || index < 0 || index >= cases.get(project)) {
    throw new RangeError("case is outside this project's cases");
  }
  return verifiers.get(project)(index);
}

export function expected(project, seed) {
  if (!verifiers.has(project)) throw new RangeError("unknown project");
  const block = blocks.get(project);
  if (!Number.isInteger(seed) || seed < 0 || seed >= (block?.seeds ?? 0)) {
    throw new RangeError("seed is outside this project's catalogue range");
  }
  return caseResult(project, block.first + seed);
}
