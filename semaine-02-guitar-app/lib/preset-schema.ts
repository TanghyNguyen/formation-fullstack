import { z } from "zod";

const progressionChordSchema = z.object({
  root_pc: z.number().int().min(0).max(11),
  chord_type: z.string().trim().min(1).max(32, "Type d'accord trop long."),
  roman: z.string().trim().max(32, "Chiffre romain trop long.").optional(),
});

const progressionChordsSchema = z
  .array(progressionChordSchema, { error: "Format des accords invalide." })
  .min(1, "La progression doit contenir au moins un accord.")
  .max(16, "Une progression contient au plus 16 accords.");

const optionalText = (max: number, message: string) =>
  z
    .string({ error: message })
    .trim()
    .max(max, message)
    .nullish()
    .transform((value) => (value ? value : null));

const presetInputSchema = z.object({
  name: z
    .string({ error: "Nom du preset invalide." })
    .trim()
    .min(1, "Le nom du preset est requis.")
    .max(80, "Nom trop long."),
  // Pas de z.coerce : Number("") vaut 0 et accepterait une fondamentale absente.
  rootPc: z
    .string({ error: "Fondamentale invalide." })
    .trim()
    .regex(/^\d{1,2}$/, "Fondamentale invalide.")
    .transform(Number)
    .pipe(z.number({ error: "Fondamentale invalide." }).max(11, "Fondamentale invalide.")),
  scaleOrChord: z
    .string({ error: "Gamme ou accord invalide." })
    .trim()
    .min(1, "Gamme ou accord requis.")
    .max(64, "Gamme ou accord trop long."),
  type: z.enum(["scale", "chord", "progression"], { error: "Type de preset invalide." }),
  cagedPos: optionalText(8, "Position CAGED invalide."),
  description: optionalText(500, "Description trop longue."),
});

export type ProgressionChord = {
  root_pc: number;
  chord_type: string;
  roman?: string;
};

export type PresetInput = z.infer<typeof presetInputSchema>;

function firstMessage(error: z.ZodError): string {
  return error.issues[0]?.message ?? "Données invalides.";
}

export function parsePresetForm(formData: FormData): PresetInput {
  const result = presetInputSchema.safeParse({
    name: formData.get("name") ?? "",
    rootPc: formData.get("rootPc") ?? "",
    scaleOrChord: formData.get("scaleOrChord") ?? "",
    type: formData.get("type") ?? "",
    cagedPos: formData.get("cagedPos"),
    description: formData.get("description"),
  });
  if (!result.success) throw new Error(firstMessage(result.error));
  return result.data;
}

export function parseProgressionChords(
  raw: FormDataEntryValue | null,
): ProgressionChord[] {
  if (typeof raw !== "string" || !raw.trim()) {
    throw new Error("Accords de la progression requis.");
  }
  let parsed: unknown;
  try {
    parsed = JSON.parse(raw);
  } catch {
    throw new Error("Format des accords invalide.");
  }
  const result = progressionChordsSchema.safeParse(parsed);
  if (!result.success) {
    const issue = result.error.issues[0];
    // Erreur sur un accord précis (chemin [index, champ]) → message générique.
    throw new Error(issue && issue.path.length > 0 ? "Accord invalide." : firstMessage(result.error));
  }
  return result.data.map(({ root_pc, chord_type, roman }) =>
    roman ? { root_pc, chord_type, roman } : { root_pc, chord_type },
  );
}

export function parsePresetId(raw: unknown): string {
  const result = z.string().trim().min(1).max(64).safeParse(raw);
  if (!result.success) throw new Error("Identifiant de preset invalide.");
  return result.data;
}
