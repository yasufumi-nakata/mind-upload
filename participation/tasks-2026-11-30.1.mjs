// Frozen verifier of catalogue 2026-11-30.1, copied from participation/tasks.mjs at commit 575e22cc.
// The schema-2 ledger upgrade uses it to reproduce the digests that version accepted.
// Only the seed source differs: every task of that version served seeds 0..255. Do not edit.
// Acceptance-side verifier. These small finite instances fit in exact JS integers.
// The implementations use different counting or reconstruction methods from the worker.
const catalog = { projects: ["unsolved", "theory", "leanneuro", "neurocore", "resources", "distributed", "openri", "engram"].map(id => ({ id, seeds: 256 })) };

function unsolved(seed) {
  const n = 5 + seed % 4;
  const pairs = [];
  for (let index = 0; index < n * n; index++) {
    const i = Math.floor(index / n);
    const j = index % n;
    if (i === j) continue;
    const tag = (i * (29 + 7 * j) + 17 * j + 11 * seed) % 101;
    const hasAmplitude = tag % 5 !== 0;
    const hasQ = (i + 2 * j + seed) % 11 !== 0;
    const significant = hasQ && (i * (53 + 11 * j) + 31 * j + 17 * seed) % 101 < 50;
    pairs.push({ hasAmplitude, zero: tag % 9 === 4, hasQ, significant });
  }
  const observed = pairs.filter(p => p.hasAmplitude);
  return {
    ordered_pairs: pairs.length,
    observed_amplitude: observed.length,
    zero_amplitude: observed.filter(p => p.zero).length,
    jointly_observed: observed.filter(p => p.hasQ).length,
    joint_significant: observed.filter(p => p.significant).length,
    significant_without_amplitude: pairs.filter(p => !p.hasAmplitude && p.significant).length,
  };
}

function theory(seed) {
  const radius = 2 + seed % 4;
  const first = [1, 0, -1, 2, -2, 3, -3][Math.floor(seed / 4) % 7];
  const second = [-1, 1, 0, 2, -2, 3, -3][Math.floor(seed / 28) % 7];
  const width = seed < 196 ? 1 : 2;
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
  return { models: outputs.length, first_pairs: firstPairs, joint_pairs: jointPairs, largest_joint_class: largest };
}

function leanneuro(seed) {
  const domains = [[0,1,2,3,4,5,6,7], [0,3,5,6], [0,1,2,3], [1,2,3,4,5,6]];
  const states = domains[Math.floor(seed / 64)];
  const masks = [seed & 7, (seed >> 3) & 7];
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
    states: states.length, first_pairs: pairCount(firstCounts), joint_pairs: pairCount(fibers.map(f => f.length)),
    exact_decoder_exists: Number(collisions.length === 0),
    first_counterexample: collisions.length ? collisions[0].slice(0, 2) : [],
  };
}

function neurocore(seed) {
  const results = { train_overlap: [0,0,0,0], validation_only: [0,0,0,0], unseen: [0,0,0,0] };
  for (let p = 0; p < 24; p++) {
    const label = (5 * p + seed) % 24;
    const group = label < 9 ? results.train_overlap : label < 15 ? results.validation_only : results.unseen;
    const windows = 16 + (p + seed) % 9;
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

function resources(seed) {
  // At 80 Hz the two square templates have zero cross-product and self-product 32.
  // After dividing out the recorded unit, their projections equal the input coefficients.
  const names = ["Fz", "Cz", "Pz", "Oz"];
  const retained = [];
  const excluded = { non_eeg: 1, bad: 0, unknown: 0 };
  for (const [i, name] of names.entries()) {
    const quality = (seed + 3 * i) % 7;
    if (quality < 2) {
      excluded[quality === 0 ? "bad" : "unknown"]++;
      continue;
    }
    retained.push([name, Math.floor(seed / 5) % 4 === i ? "M1" : "FCz",
      (seed + 2 * i) % 7 - 3, (Math.floor(seed / 7) + i) % 5 - 2]);
  }
  return { retained, excluded };
}

function distributed(seed) {
  const shardCount = 3 + seed % 4;
  const side = 3 + Math.floor(seed / 4) % 6;
  const u = [1, -1, 2, -2, 0][Math.floor(seed / 24) % 5];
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
  // A repeated worker ID (0) or a perturbed bin (1) each requires one further independent report.
  let repairs = 0;
  for (let shard = 0; shard < shardCount; shard++) {
    if ((seed + 3 * shard) % 7 <= 1) repairs++;
  }
  return {
    shards: shardCount, extra_replicas: repairs, models: predictions.length,
    within_shard_pairs: within, cross_shard_pairs: cross, all_pairs: within + cross,
  };
}

function openri(seed) {
  const n = 4 + seed % 14;
  const positive = (5 * seed + 1) % (n + 1);
  const extreme = Math.abs(2 * positive - n);
  let total = 0;
  let numerator = 0;
  let ways = 1;
  for (let k = 0; k <= n; k++) {
    if (Math.abs(2 * k - n) >= extreme) numerator += ways;
    total += ways;
    ways = ways * (n - k) / (k + 1);
  }
  const digits = 2 + Math.floor(seed / 14) % 3;
  const scale = 10 ** digits;
  const scaled = numerator * scale;
  const rounded = Math.floor(scaled / total) + Number(2 * (scaled % total) >= total);
  const adjustment = [0, 1, -1][Math.floor(seed / 42) % 3];
  const reported = Math.min(scale, Math.max(0, rounded + adjustment));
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
// The catalogue fixes each project's seed range for its version; the worker reads the same field.
const seeds = new Map(catalog.projects.map(p => [p.id, p.seeds]));

export function expected(project, seed) {
  if (!verifiers.has(project)) throw new RangeError("unknown project");
  if (!Number.isInteger(seed) || seed < 0 || seed >= (seeds.get(project) ?? 0)) {
    throw new RangeError("seed is outside this project's catalogue range");
  }
  return verifiers.get(project)(seed);
}
