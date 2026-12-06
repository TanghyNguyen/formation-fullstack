import { beforeEach, describe, expect, it } from "vitest";
import {
  DEFAULT_PLAYBACK_PREFS,
  getPlaybackPrefsSnapshot,
  normalizeMetronomeBeats,
  normalizePlaybackPrefs,
  resolveMetronomeBeats,
  updatePlaybackPrefs,
  writePlaybackPrefs,
} from "@/lib/playback-prefs";

describe("normalizePlaybackPrefs", () => {
  it("borne les valeurs hors limites", () => {
    const prefs = normalizePlaybackPrefs({ bpm: 500, beatsPerChord: 0 });
    expect(prefs.bpm).toBe(200);
    expect(prefs.beatsPerChord).toBe(1);
  });

  it("remplace les valeurs invalides par les défauts", () => {
    const prefs = normalizePlaybackPrefs({
      bpm: Number.NaN,
      loop: "oui" as unknown as boolean,
    });
    expect(prefs.bpm).toBe(DEFAULT_PLAYBACK_PREFS.bpm);
    expect(prefs.loop).toBe(DEFAULT_PLAYBACK_PREFS.loop);
  });
});

describe("normalizeMetronomeBeats", () => {
  it("trie, dédoublonne et filtre 1..16", () => {
    expect(normalizeMetronomeBeats([3, 1, 3, 20, "x"])).toEqual([1, 3]);
  });

  it("retombe sur [1] si la liste est vide", () => {
    expect(normalizeMetronomeBeats([])).toEqual([1]);
  });

  it("renvoie une copie des défauts (pas la même référence)", () => {
    const beats = normalizeMetronomeBeats(null);
    expect(beats).toEqual(DEFAULT_PLAYBACK_PREFS.metronomeBeats);
    expect(beats).not.toBe(DEFAULT_PLAYBACK_PREFS.metronomeBeats);
  });
});

describe("resolveMetronomeBeats", () => {
  it("active les nouveaux temps quand la mesure s'allonge", () => {
    expect(resolveMetronomeBeats([1, 2, 3, 4], 6, 4)).toEqual([1, 2, 3, 4, 5, 6]);
  });

  it("retire les temps hors mesure quand elle raccourcit", () => {
    expect(resolveMetronomeBeats([1, 4], 2, 4)).toEqual([1]);
  });

  it("garde au moins le temps 1", () => {
    expect(resolveMetronomeBeats([4], 2, 4)).toEqual([1]);
  });
});

describe("updatePlaybackPrefs", () => {
  beforeEach(() => {
    localStorage.clear();
  });

  it("fusionne sur l'état courant sans écraser les autres réglages", () => {
    writePlaybackPrefs({ ...DEFAULT_PLAYBACK_PREFS, beatsPerChord: 8 });
    updatePlaybackPrefs({ loop: false });
    const prefs = getPlaybackPrefsSnapshot();
    expect(prefs.beatsPerChord).toBe(8);
    expect(prefs.loop).toBe(false);
  });

  it("persiste dans localStorage", () => {
    updatePlaybackPrefs({ bpm: 120 });
    const raw = localStorage.getItem("guitar-app:playback-prefs");
    expect(raw && JSON.parse(raw).bpm).toBe(120);
  });
});
