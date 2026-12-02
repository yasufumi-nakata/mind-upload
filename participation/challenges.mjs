// Rules for open challenges that participants solve by splitting them into smaller ones.
// A challenge asks for observations that distinguish every pair of its states. A group of states that
// no accepted observation separates yet is an open class. An accepted step splits one open class in two;
// each half is a smaller challenge, and a class is solved once all of its parts are solved.
// The official intake, the participation page and the tests share these functions.

export const classPattern = /^r[01]{0,64}$/;
export const observations = ["parity"];

// The value a parity observation reads: the parity of the bits that the state and the mask share.
export function parity(state, mask) {
  let bits = state & mask;
  let value = 0;
  while (bits) {
    value ^= bits & 1;
    bits >>>= 1;
  }
  return value;
}

export const pairs = count => count * (count - 1) / 2;

export function validDefinition(def) {
  const text = value => typeof value === "string" && value.trim().length > 0 && value.length <= 600;
  const limit = Number.isInteger(def?.bits) && def.bits >= 1 && def.bits <= 8 ? 2 ** def.bits : 0;
  return Boolean(def) && typeof def.id === "string" && /^[a-z0-9-]{3,64}$/.test(def.id) && typeof def.project === "string"
    && observations.includes(def.observation) && limit > 0
    && Array.isArray(def.states) && def.states.length >= 2 && def.states.length <= 64
    && def.states.every(s => Number.isInteger(s) && s >= 0 && s < limit) && new Set(def.states).size === def.states.length
    && Array.isArray(def.existing_masks) && def.existing_masks.every(m => Number.isInteger(m) && m >= 0 && m < limit)
    && ["title_ja", "title_en", "question_ja", "question_en"].every(key => text(def[key]));
}

function split(states, mask) {
  const groups = [[], []];
  for (const state of states) groups[parity(state, mask)].push(state);
  return groups[0].length && groups[1].length ? groups : null;
}

function divide(classes, id, mask, groups, by) {
  Object.assign(classes[id], { status: "split", mask, by, children: [id + "0", id + "1"] });
  groups.forEach((states, bit) => {
    classes[id + bit] = { states, status: "open", mask: null, by: null, children: [] };
  });
}

// A leaf with fewer than two states is solved; a split class is solved when every part is solved.
function settle(classes, id) {
  const node = classes[id];
  if (node.children.length) {
    for (const child of node.children) settle(classes, child);
    if (node.children.every(child => classes[child].status === "solved")) node.status = "solved";
  } else if (node.states.length < 2) {
    node.status = "solved";
  }
}

// The starting classes: the existing observations of the verified case, applied in order.
export function initialClasses(def) {
  const classes = { r: { states: [...def.states], status: "open", mask: null, by: null, children: [] } };
  let leaves = ["r"];
  for (const mask of def.existing_masks) {
    const next = [];
    for (const id of leaves) {
      const groups = split(classes[id].states, mask);
      if (!groups) {
        next.push(id);
        continue;
      }
      divide(classes, id, mask, groups, "existing");
      next.push(id + "0", id + "1");
    }
    leaves = next;
  }
  settle(classes, "r");
  return classes;
}

// Checks one observation against one open class without changing anything.
export function evaluateStep(def, classes, classId, mask) {
  if (typeof classId !== "string" || !classPattern.test(classId) || !Object.hasOwn(classes, classId)) return { error: "unknown_class" };
  const node = classes[classId];
  if (node.status !== "open") return { error: "class_not_open" };
  if (!Number.isInteger(mask) || mask < 1 || mask >= 2 ** def.bits) return { error: "invalid_mask" };
  const groups = split(node.states, mask);
  if (!groups) return { error: "no_progress" };
  const separated = groups[0].flatMap(a => groups[1].map(b => (a < b ? [a, b] : [b, a])))
    .sort((x, y) => x[0] - y[0] || x[1] - y[1]);
  return { class: classId, mask, groups, separated, children: [classId + "0", classId + "1"] };
}

// Returns the classes after an accepted step; `by` names the step that made the split.
export function applyStep(def, classes, classId, mask, by) {
  const outcome = evaluateStep(def, classes, classId, mask);
  if (outcome.error) return outcome;
  const next = structuredClone(classes);
  divide(next, classId, mask, outcome.groups, by);
  settle(next, "r");
  return { ...outcome, classes: next };
}

export function summarize(def, classes) {
  const open = Object.entries(classes).filter(([, node]) => node.status === "open")
    .map(([id, node]) => ({ class: id, states: [...node.states], pairs: pairs(node.states.length) }))
    .sort((a, b) => a.class.localeCompare(b.class));
  const masks = Object.values(classes).filter(node => node.by && node.by !== "existing").map(node => node.mask);
  return {
    status: classes.r.status === "solved" ? "solved" : "open",
    total_pairs: pairs(def.states.length),
    remaining_pairs: open.reduce((sum, node) => sum + node.pairs, 0),
    open_classes: open,
    masks_used: [...new Set(masks)].sort((a, b) => a - b),
  };
}

// Rebuilds the class map from a published board entry, so a browser or agent can check a step locally.
export function classesFromBoard(entry) {
  const classes = {};
  for (const node of entry.classes) {
    classes[node.class] = { states: [...node.states], status: node.status, mask: node.mask, by: node.by, children: [...node.children] };
  }
  return classes;
}
