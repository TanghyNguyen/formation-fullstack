import { beforeEach, describe, expect, it } from "vitest";
import {
  clearPlaybackProgression,
  loadPlaybackProgression,
  savePlaybackProgression,
} from "@/lib/progression-playback";

const chords = [
  { root_pc: 0, chord_type: "M", roman: "I" },
  { root_pc: 7, chord_type: "M", roman: "V" },
];

describe("progression-playback", () => {
  beforeEach(() => {
    sessionStorage.clear();
  });

  it("sauvegarde puis recharge une progression", () => {
    savePlaybackProgression({ name: "  Pop  ", chords });
    expect(loadPlaybackProgression()).toEqual({ name: "Pop", chords });
  });

  it("ignore une progression sans nom", () => {
    savePlaybackProgression({ name: "   ", chords });
    expect(loadPlaybackProgression()).toBeNull();
  });

  it("filtre les accords invalides au chargement", () => {
    sessionStorage.setItem(
      "guitar-app:progression-playback",
      JSON.stringify({ name: "Test", chords: [chords[0], { foo: 1 }] }),
    );
    expect(loadPlaybackProgression()?.chords).toEqual([chords[0]]);
  });

  it("renvoie null si le JSON est corrompu", () => {
    sessionStorage.setItem("guitar-app:progression-playback", "{oops");
    expect(loadPlaybackProgression()).toBeNull();
  });

  it("efface la progression", () => {
    savePlaybackProgression({ name: "Pop", chords });
    clearPlaybackProgression();
    expect(loadPlaybackProgression()).toBeNull();
  });
});
