"use server";

import { auth } from "@/auth";
import prisma from "@/lib/prisma";
import { revalidatePath } from "next/cache";
import type { Prisma } from "@/app/generated/prisma/client";
import {
  parsePresetForm,
  parsePresetId,
  parseProgressionChords,
} from "@/lib/preset-schema";

async function requireUserId(): Promise<string> {
  const session = await auth();
  if (!session?.user?.id) {
    throw new Error("Unauthorized");
  }
  return session.user.id;
}

export async function createPreset(formData: FormData) {
  const userId = await requireUserId();
  const input = parsePresetForm(formData);
  const isProgression = input.type === "progression";

  await prisma.preset.create({
    data: {
      userId,
      name: input.name,
      rootPc: input.rootPc,
      scaleOrChord: input.scaleOrChord,
      type: input.type,
      cagedPos: isProgression ? null : input.cagedPos,
      description: isProgression ? input.description : null,
      chords: isProgression
        ? (parseProgressionChords(formData.get("chords")) as Prisma.InputJsonValue)
        : undefined,
    },
  });
  revalidatePath("/");
  revalidatePath("/chords");
}

export async function deletePreset(presetId: string) {
  const userId = await requireUserId();
  const id = parsePresetId(presetId);

  // Filtre sur userId : un utilisateur ne peut supprimer que ses propres presets.
  await prisma.preset.deleteMany({
    where: { id, userId },
  });
  revalidatePath("/");
  revalidatePath("/chords");
}
