import { describe, expect, it } from "vitest";
import {
  parsePresetForm,
  parsePresetId,
  parseProgressionChords,
} from "@/lib/preset-schema";

function form(entries: Record<string, string>): FormData {
  const data = new FormData();
  for (const [key, value] of Object.entries(entries)) data.set(key, value);
  return data;
}

describe("parsePresetForm", () => {
  it("accepte un preset de gamme valide", () => {
    const input = parsePresetForm(
      form({ name: " Ma gamme ", rootPc: "4", scaleOrChord: "major", type: "scale" }),
    );
    expect(input).toEqual({
      name: "Ma gamme",
      rootPc: 4,
      scaleOrChord: "major",
      type: "scale",
      cagedPos: null,
      description: null,
    });
  });

  it("refuse un nom vide", () => {
    expect(() =>
      parsePresetForm(form({ name: " ", rootPc: "0", scaleOrChord: "major", type: "scale" })),
    ).toThrow("Le nom du preset est requis.");
  });

  it("refuse une fondamentale hors 0..11", () => {
    expect(() =>
      parsePresetForm(form({ name: "X", rootPc: "12", scaleOrChord: "major", type: "scale" })),
    ).toThrow("Fondamentale invalide.");
  });

  it("refuse une fondamentale absente", () => {
    expect(() =>
      parsePresetForm(form({ name: "X", rootPc: "", scaleOrChord: "major", type: "scale" })),
    ).toThrow("Fondamentale invalide.");
  });

  it("refuse un type inconnu", () => {
    expect(() =>
      parsePresetForm(form({ name: "X", rootPc: "0", scaleOrChord: "major", type: "admin" })),
    ).toThrow("Type de preset invalide.");
  });

  it("refuse une description trop longue", () => {
    expect(() =>
      parsePresetForm(
        form({
          name: "X",
          rootPc: "0",
          scaleOrChord: "major",
          type: "progression",
          description: "a".repeat(501),
        }),
      ),
    ).toThrow("Description trop longue.");
  });

  it("accepte la clé de gamme la plus longue", () => {
    const input = parsePresetForm(
      form({ name: "X", rootPc: "0", scaleOrChord: "doubleHarmonicMinor", type: "scale" }),
    );
    expect(input.scaleOrChord).toBe("doubleHarmonicMinor");
  });

  it("refuse une gamme ou un accord trop long", () => {
    expect(() =>
      parsePresetForm(
        form({ name: "X", rootPc: "0", scaleOrChord: "a".repeat(65), type: "scale" }),
      ),
    ).toThrow("Gamme ou accord trop long.");
  });

  it("refuse une position CAGED invalide", () => {
    expect(() =>
      parsePresetForm(
        form({ name: "X", rootPc: "0", scaleOrChord: "M", type: "chord", cagedPos: "ABCDEFGHI" }),
      ),
    ).toThrow("Position CAGED invalide.");
  });
});

describe("parseProgressionChords", () => {
  it("parse et nettoie les accords", () => {
    const chords = parseProgressionChords(
      JSON.stringify([{ root_pc: 0, chord_type: " M ", roman: " I " }, { root_pc: 7, chord_type: "M", roman: "" }]),
    );
    expect(chords).toEqual([
      { root_pc: 0, chord_type: "M", roman: "I" },
      { root_pc: 7, chord_type: "M" },
    ]);
  });

  it("refuse un JSON invalide", () => {
    expect(() => parseProgressionChords("{oops")).toThrow("Format des accords invalide.");
  });

  it("refuse une liste vide", () => {
    expect(() => parseProgressionChords("[]")).toThrow(
      "La progression doit contenir au moins un accord.",
    );
  });

  it("refuse une fondamentale d'accord invalide", () => {
    expect(() =>
      parseProgressionChords(JSON.stringify([{ root_pc: 13, chord_type: "M" }])),
    ).toThrow("Accord invalide.");
  });

  it("accepte des types d'accord et chiffres romains réels", () => {
    expect(
      parseProgressionChords(JSON.stringify([{ root_pc: 10, chord_type: "madd9", roman: "bVIImaj7" }])),
    ).toEqual([{ root_pc: 10, chord_type: "madd9", roman: "bVIImaj7" }]);
  });

  it("refuse un type d'accord trop long", () => {
    expect(() =>
      parseProgressionChords(JSON.stringify([{ root_pc: 0, chord_type: "M".repeat(33) }])),
    ).toThrow("Accord invalide.");
  });

  it("refuse un chiffre romain trop long", () => {
    expect(() =>
      parseProgressionChords(JSON.stringify([{ root_pc: 0, chord_type: "M", roman: "I".repeat(33) }])),
    ).toThrow("Accord invalide.");
  });

  it("refuse une valeur absente", () => {
    expect(() => parseProgressionChords(null)).toThrow("Accords de la progression requis.");
  });
});

describe("parsePresetId", () => {
  it("accepte un identifiant cuid", () => {
    expect(parsePresetId("clx123abc")).toBe("clx123abc");
  });

  it("refuse une valeur vide", () => {
    expect(() => parsePresetId("")).toThrow("Identifiant de preset invalide.");
  });
});
