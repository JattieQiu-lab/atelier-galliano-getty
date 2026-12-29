"""Curated design tokens & aesthetic palettes: Galliano Couture × Getty Travertine × Beverly Hills Regency."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class AtelierPalette:
    """Complete color, typography, and mood specification for a luxury aesthetic house."""

    id: str
    name: str
    subtitle: str
    bg: str
    surface: str
    surface_alt: str
    ink: str
    muted: str
    accent: str
    accent_secondary: str
    hairline: str
    display_font: str
    body_font: str
    mood_note: str


PALETTES: dict[str, AtelierPalette] = {
    "galliano-couture": AtelierPalette(
        id="galliano-couture",
        name="Galliano Atelier",
        subtitle="Dior Haute Couture · Obsidian Velvet, Crimson Silk & Baroque Gold",
        bg="#120D0E",
        surface="#1C1416",
        surface_alt="#261B1E",
        ink="#F5ECE0",
        muted="#C4B4A2",
        accent="#C8A252",
        accent_secondary="#8E2430",
        hairline="#4A3830",
        display_font="Georgia",
        body_font="Georgia",
        mood_note="Theatrical Parisian chiaroscuro, gilded filigree tension, and romantic decadence.",
    ),
    "getty-travertine": AtelierPalette(
        id="getty-travertine",
        name="Getty Travertine",
        subtitle="The Getty Center, LA · Sun-Washed Roman Stone & Museum Bronze",
        bg="#F4EFE6",
        surface="#FAF7F1",
        surface_alt="#E9E0D1",
        ink="#1E1D1B",
        muted="#686156",
        accent="#9A7B4F",
        accent_secondary="#4E626E",
        hairline="#D4C7B4",
        display_font="Georgia",
        body_font="Georgia",
        mood_note="Richard Meier architectural geometry, radiant California coastal light, and curatorial serenity.",
    ),
    "beverly-regency": AtelierPalette(
        id="beverly-regency",
        name="Beverly Hills Regency",
        subtitle="Sunset Boulevard Villa · Palm Emerald, Blush Plaster & Champagne Brass",
        bg="#F7EAE3",
        surface="#FFF9F5",
        surface_alt="#EEDBD1",
        ink="#16352C",
        muted="#5B6B63",
        accent="#C49A52",
        accent_secondary="#C9645B",
        hairline="#DFC6B9",
        display_font="Georgia",
        body_font="Georgia",
        mood_note="Old-money Hollywood Regency villa warmth, lush botanical emerald, and gilded courtyard light.",
    ),
}


def get_palette(palette_id: str) -> AtelierPalette:
    if palette_id not in PALETTES:
        valid = ", ".join(PALETTES.keys())
        raise ValueError(f"Unknown palette '{palette_id}'. Choose one of: {valid}")
    return PALETTES[palette_id]
