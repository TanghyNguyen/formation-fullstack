"""Deux diapositives de calage. Le texte de la soutenance vient ensuite."""

from deck import Slide

SLIDES = (
    Slide(
        kind="title",
        kicker="C2RT",
        title="Guitar App",
        subtitle="Soutenance CDA",
        notes="Bonjour, je présente Guitar App. Cette diapositive cale le titre.",
    ),
    Slide(
        kind="bullets",
        title="Calage",
        bullets=(
            "Le bandeau, le pied et les notes sont en place.",
            "Le texte de la soutenance n'est pas encore écrit.",
        ),
        notes="Je vérifie que la seconde diapositive a des puces, un pied et des notes.",
    ),
)
