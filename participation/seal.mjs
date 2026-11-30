// The browser and the stdin client use the same wire format and Web Crypto operations.
const alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_";
const rsa = {name: "RSA-OAEP", hash: "SHA-256"};
const utf8 = new TextEncoder();
const fields = ["locator", "observation", "next_check"];
const node = globalThis.process?.release?.name === "node";

async function webCrypto() {
  if (globalThis.crypto?.subtle) return globalThis.crypto;
  if (node) return (await import("node:crypto")).webcrypto;
  throw new Error("secure_web_crypto_required");
}

function exactKeys(object, names) {
  return object !== null && typeof object === "object" && !Array.isArray(object) &&
    Object.keys(object).length === names.length && names.every(k => Object.hasOwn(object, k));
}

function validKid(value) {
  return typeof value === "string" && value.length > 0 && value.length <= 80 &&
    !/[^a-zA-Z0-9._-]/u.test(value);
}

function base64url(bytes) {
  let binary = "";
  for (const byte of new Uint8Array(bytes)) binary += String.fromCharCode(byte);
  return btoa(binary).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
}

function bytesFromBase64url(value) {
  const binary = atob(value.replace(/-/g, "+").replace(/_/g, "/"));
  return Uint8Array.from(binary, char => char.charCodeAt(0));
}

function encodedBytes(value, min, max = min) {
  if (typeof value !== "string" || value.length > Math.ceil(max * 4 / 3)) return false;
  const bytes = Math.floor(value.length * 3 / 4);
  const tail = value.length % 4;
  if (bytes < min || bytes > max || tail === 1 || /[^a-zA-Z0-9_-]/u.test(value)) return false;
  // Unpadded encoding still requires the unused bits in the last character to be zero.
  const last = alphabet.indexOf(value.at(-1));
  return tail === 0 || (tail === 2 && (last & 15) === 0) || (tail === 3 && (last & 3) === 0);
}

export function validateEnvelope(envelope, kid) {
  return validKid(kid) && exactKeys(envelope, ["v", "kid", "ek", "iv", "ct", "commitment"]) &&
    envelope.v === 1 && envelope.kid === kid && encodedBytes(envelope.ek, 384) &&
    encodedBytes(envelope.iv, 12) && encodedBytes(envelope.ct, 17, 16384) &&
    typeof envelope.commitment === "string" && envelope.commitment.length === 64 &&
    !/[^0-9a-f]/u.test(envelope.commitment);
}

function checkText(note) {
  for (const field of fields) {
    const value = note[field];
    const max = field === "locator" ? 256 : 600;
    if (typeof value !== "string" || !value.length || value.length > max * 2 || [...value].length > max)
      throw new Error("invalid_note");
  }
}

export function validProposalText(value) {
  if (typeof value !== "string") return false;
  const trimmed = value.trim();
  if (trimmed.length < 10 || trimmed.length > 1200) return false;
  const count = [...trimmed].length;
  const prohibited = /[\u0000-\u0008\u000b-\u001f\u007f-\u009f\u061c\u200e\u200f\u202a-\u202e\u2066-\u2069]|https?:\/\/|-----BEGIN|(?:sk-|gh[pousr]_|github_pat_)[a-z0-9_-]{12,}/iu;
  return count >= 10 && count <= 600 && !prohibited.test(value);
}

export async function commitmentFor(payload) {
  if (!exactKeys(payload, ["salt", ...fields]) || !encodedBytes(payload.salt, 16))
    throw new Error("invalid_note");
  checkText(payload);
  const bytes = utf8.encode(JSON.stringify([payload.salt, payload.locator, payload.observation, payload.next_check]));
  const crypto = await webCrypto();
  const digest = new Uint8Array(await crypto.subtle.digest("SHA-256", bytes));
  return Array.from(digest, b => b.toString(16).padStart(2, "0")).join("");
}

async function importRsa(crypto, jwk, privateKey) {
  if (!validKid(jwk?.kid) || jwk.kty !== "RSA" || !encodedBytes(jwk.n, 384) ||
      (jwk.alg !== undefined && jwk.alg !== "RSA-OAEP-256")) throw new Error("invalid_review_key");
  if (!privateKey && ["d", "p", "q", "dp", "dq", "qi", "oth"].some(k => Object.hasOwn(jwk, k)))
    throw new Error("public_review_key_required");
  if (privateKey && !jwk.d) throw new Error("private_review_key_required");
  const wrap = privateKey ? "unwrapKey" : "wrapKey";
  const direct = privateKey ? "decrypt" : "encrypt";
  const usage = jwk.key_ops && !jwk.key_ops.includes(wrap) ? direct : wrap;
  const key = await crypto.subtle.importKey("jwk", jwk, rsa, false, [usage]);
  if (key.algorithm.modulusLength !== 3072) throw new Error("invalid_review_key");
  return {key, usage};
}

export async function sealNote(jwk, note) {
  if (!exactKeys(note, fields) || !validProposalText(note.observation) || !validProposalText(note.next_check))
    throw new Error("invalid_note");
  const draft = {locator: note.locator, observation: note.observation.trim(), next_check: note.next_check.trim()};
  checkText(draft);
  const crypto = await webCrypto();
  const {key, usage} = await importRsa(crypto, jwk, false);
  const salt = base64url(crypto.getRandomValues(new Uint8Array(16)));
  const payload = {salt, ...draft};
  const iv = crypto.getRandomValues(new Uint8Array(12));
  const aes = await crypto.subtle.generateKey({name: "AES-GCM", length: 256}, true, ["encrypt"]);
  let encryptedKey;
  if (usage === "wrapKey") {
    encryptedKey = await crypto.subtle.wrapKey("raw", aes, key, rsa);
  } else {
    const raw = new Uint8Array(await crypto.subtle.exportKey("raw", aes));
    try { encryptedKey = await crypto.subtle.encrypt(rsa, key, raw); }
    finally { raw.fill(0); }
  }
  const ciphertext = await crypto.subtle.encrypt({name: "AES-GCM", iv, tagLength: 128}, aes,
    utf8.encode(JSON.stringify(payload)));
  return {v: 1, kid: jwk.kid, ek: base64url(encryptedKey), iv: base64url(iv),
    ct: base64url(ciphertext), commitment: await commitmentFor(payload)};
}

export async function openNote(jwk, envelope) {
  if (!validateEnvelope(envelope, jwk?.kid)) throw new Error("invalid_envelope");
  const crypto = await webCrypto();
  const {key, usage} = await importRsa(crypto, jwk, true);
  const encryptedKey = bytesFromBase64url(envelope.ek);
  let aes;
  if (usage === "unwrapKey") {
    aes = await crypto.subtle.unwrapKey("raw", encryptedKey, key, rsa, {name: "AES-GCM"}, false, ["decrypt"]);
  } else {
    const raw = new Uint8Array(await crypto.subtle.decrypt(rsa, key, encryptedKey));
    try { aes = await crypto.subtle.importKey("raw", raw, {name: "AES-GCM"}, false, ["decrypt"]); }
    finally { raw.fill(0); }
  }
  if (aes.algorithm.length !== 256) throw new Error("invalid_content_key");
  const clear = await crypto.subtle.decrypt({name: "AES-GCM", iv: bytesFromBase64url(envelope.iv), tagLength: 128},
    aes, bytesFromBase64url(envelope.ct));
  const payload = JSON.parse(new TextDecoder("utf-8", {fatal: true}).decode(clear));
  if (await commitmentFor(payload) !== envelope.commitment) throw new Error("commitment_mismatch");
  return payload;
}

if (node && process.argv[1] && import.meta.url === (await import("node:url")).pathToFileURL(process.argv[1]).href) {
  try {
    const chunks = [];
    let length = 0;
    for await (const chunk of process.stdin) {
      length += chunk.length;
      if (length > 32768) throw new Error("input_too_large");
      chunks.push(chunk);
    }
    const input = JSON.parse(Buffer.concat(chunks).toString("utf8"));
    if (!exactKeys(input, ["key", "note"])) throw new Error("invalid_input");
    process.stdout.write(JSON.stringify(await sealNote(input.key, input.note)) + "\n");
  } catch {
    process.stderr.write("編集提案を暗号化できませんでした。公開鍵と入力形式をご確認ください。\n");
    process.exitCode = 1;
  }
}
