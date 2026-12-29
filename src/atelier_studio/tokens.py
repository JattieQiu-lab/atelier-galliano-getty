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
    accent_text: str
    hairline: str
    display_font: str
    body_font: str
    mood_note: str
    hero_art: str
    plate_art: str


PALETTES: dict[str, AtelierPalette] = {
    "galliano-couture": AtelierPalette(
        id="galliano-couture",
        name="Galliano Atelier",
        subtitle="Dior Haute Couture · Obsidian Velvet, Crimson Silk & Baroque Gold",
        bg="#100B0C",
        surface="#1B1315",
        surface_alt="#261B1E",
        ink="#F7EFE4",
        muted="#C9B9A6",
        accent="#D4AF63",
        accent_secondary="#8E2430",
        accent_text="#E2C27A",
        hairline="#4F3D33",
        display_font="Georgia",
        body_font="Georgia",
        mood_note="Theatrical Parisian chiaroscuro, gilded filigree tension, and romantic decadence.",
        hero_art="galliano_couture_hero.jpg",
        plate_art="galliano_couture_plate.jpg",
    ),
    "getty-travertine": AtelierPalette(
        id="getty-travertine",
        name="Getty Travertine",
        subtitle="The Getty Center, LA · Sun-Washed Roman Stone & Museum Bronze",
        bg="#F4EFE6",
        surface="#FAF7F1",
        surface_alt="#E9E0D1",
        ink="#1B1A18",
        muted="#575046",
        accent="#9A7B4F",
        accent_secondary="#3E5460",
        accent_text="#755930",
        hairline="#CFC2AE",
        display_font="Georgia",
        body_font="Georgia",
        mood_note="Richard Meier architectural geometry, radiant California coastal light, and curatorial serenity.",
        hero_art="getty_center_hero.jpg",
        plate_art="getty_villa_plate.jpg",
    ),
    "beverly-regency": AtelierPalette(
        id="beverly-regency",
        name="Beverly Hills Regency",
        subtitle="Sunset Boulevard Villa · Palm Emerald, Blush Plaster & Champagne Brass",
        bg="#F7EAE3",
        surface="#FFF9F5",
        surface_alt="#EEDBD1",
        ink="#14332A",
        muted="#4A5B53",
        accent="#B5893D",
        accent_secondary="#B8534A",
        accent_text="#7E5B21",
        hairline="#DAC0B2",
        display_font="Georgia",
        body_font="Georgia",
        mood_note="Old-money Hollywood Regency villa warmth, lush botanical emerald, and gilded courtyard light.",
        hero_art="beverly_hills_hero.jpg",
        plate_art="beverly_hills_plate.jpg",
    ),
}


def get_palette(palette_id: str) -> AtelierPalette:
    if palette_id not in PALETTES:
        valid = ", ".join(PALETTES.keys())
        raise ValueError(f"Unknown palette '{palette_id}'. Choose one of: {valid}")
    return PALETTES[palette_id]
