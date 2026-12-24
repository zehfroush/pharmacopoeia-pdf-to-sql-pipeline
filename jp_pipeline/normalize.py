"""Repair glyphs that this PDF's fonts map to the wrong characters.

The percent sign is the hard one: it extracts as the letter "z". All 163
isolated "z" in the source were reviewed. Only two uses are real: "m/z" and
"charge number (z)". These rules hold for this source file only.
"""
import re

ISOLATED_Z = re.compile(r"(?<![A-Za-z0-9])z(?![A-Za-z0-9])")
LEFTOVER_GLYPHS = re.compile("[ˆ‰Š](?=[A-Za-z])|(?<=[A-Za-z])[ˆ‰Š]|(?<=\\d)9C\\b")
_SENTINEL = "\uE000"


def normalize(text):
    """Return (normalized_text, counts of each isolated-z decision)."""
    # Ligatures, only next to letters.
    out = re.sub(r"ˆ(?=[A-Za-z])", "fi", text)
    out = re.sub(r"‰(?=[A-Za-z])", "fl", out)
    out = re.sub(r"(?<=[A-Za-z])Š", "ff", out)

    # Symbols, only in numeric contexts.
    out = re.sub(r"(?<=\d)9C\b", "°C", out)
    out = re.sub(r"(?<=\d)z\b", "%", out)
    out = re.sub(r"RSD\s*\(z\)", "RSD (%)", out, flags=re.IGNORECASE)

    out = out.replace("\r\n", "\n").replace("\r", "\n")
    out = re.sub(r"\n{3,}", "\n\n", out).strip()

    # Hide the real z, convert the rest, then put the real z back.
    out, mz = re.subn(r"(?i)(m\s*/\s*)z\b", rf"\g<1>{_SENTINEL}", out)
    out, charge = re.subn(
        r"(?i)(charge\s+number\s*\(\s*)z(\s*\))", rf"\g<1>{_SENTINEL}\g<2>", out
    )
    out, percent = ISOLATED_Z.subn("%", out)
    return out.replace(_SENTINEL, "z"), {
        "z_to_percent": percent,
        "mz_kept": mz,
        "charge_z_kept": charge,
    }
