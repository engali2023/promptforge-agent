"""110 practical composition and framing patterns for prompt construction."""
from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class CompositionFrame:
    id: str
    category: str
    name: str
    use_when: str
    prompt_instruction: str

_FAMILIES = [
("Balance & Geometry", ["Rule of Thirds","Golden Ratio","Golden Spiral","Dynamic Symmetry","Central Symmetry","Radial Balance","Asymmetrical Balance","Triangular Composition","Pyramid Composition","Golden Triangle"], "Use for visual hierarchy, balance, and a deliberate focal path.", "Place the primary subject according to the selected geometric structure; keep secondary elements subordinate and preserve clear hierarchy."),
("Framing & Boundaries", ["Frame Within a Frame","Natural Frame","Architectural Frame","Foreground Frame","Doorway Frame","Window Frame","Negative Space Frame","Partial Occlusion","Edge Frame","Layered Border Frame"], "Use to create depth, context, intimacy, or visual separation.", "Use a purposeful foreground or environmental frame without obscuring defining subject features."),
("Lines & Direction", ["Leading Lines","Converging Lines","Diagonal Lines","S-Curve","Curved Path","Vertical Dominance","Horizontal Bands","Radial Lines","Z-Pattern Flow","L-Shape Flow"], "Use to guide the eye and communicate motion, scale, or order.", "Construct clear directional lines that lead the eye toward the main subject and avoid competing tangents."),
("Space & Minimalism", ["Negative Space","Minimalist Isolation","Breathing Room","Low-Horizon Space","High-Horizon Space","Subject Against Void","Sparse Still Life","Off-Center Isolation","Whitespace Architecture","Silhouette in Space"], "Use for premium, contemplative, editorial, or graphic compositions.", "Reserve intentional uncluttered space around the subject; use empty areas as an active design element."),
("Depth & Layers", ["Foreground-Midground-Background","Atmospheric Perspective","Forced Perspective","Deep Focus Layers","Shallow Focus Isolation","Overlapping Planes","Scale Progression","Tunnel Depth","Dutch Depth","Parallax Layering"], "Use to communicate dimensionality, scale, and spatial relationships.", "Separate foreground, subject plane, and background with controlled overlap, perspective, and depth cues."),
("Camera Position & Angle", ["Eye-Level","Low Angle","High Angle","Bird's-Eye View","Worm's-Eye View","Overhead Flat Lay","Three-Quarter View","Profile View","Rear Three-Quarter","POV Composition"], "Use to control authority, vulnerability, clarity, and viewer relationship.", "Choose camera position intentionally and describe subject orientation, horizon, and spatial relationship."),
("Scale & Cropping", ["Extreme Wide Establishing","Wide Environmental Portrait","Full-Body Frame","Medium Shot","Medium Close-Up","Close-Up","Extreme Close-Up","Macro Detail","Tight Crop","Bleed-Off-Frame Crop"], "Use to control information density, emotional proximity, and detail emphasis.", "Specify shot scale and crop boundaries; retain enough context for the intended message."),
("Motion & Energy", ["Diagonal Action","Directional Momentum","Radial Motion","Freeze-Frame Energy","Motion Blur Trail","Panning Suggestion","Converging Action","Asymmetric Tension","Tilted Horizon","Sequential Gesture"], "Use to suggest movement, urgency, dynamism, or kinetic energy.", "Arrange pose, gesture, diagonals, and environmental cues to imply a readable direction of motion."),
("Product & Commercial", ["Hero Product Center","Three-Point Product Stage","Pedestal Hero","Floating Product Illusion","Ingredient Orbit","Product in Context","Macro Material Detail","Reflection Stage","Silhouette Reveal","Negative-Space Packshot"], "Use for commercial product clarity, premium presentation, and brand recall.", "Keep product identity, proportions, label placement, and materials accurate; stage it as the unmistakable hero."),
("Portrait & Human Subject", ["Environmental Portrait","Head-and-Shoulders","Candid Off-Center Portrait","Profile Silhouette","Layered Group Portrait","Intimate Close Portrait","Portrait Through Glass","Gesture-Led Portrait","Subject in Reflection","Portrait with Contextual Negative Space"], "Use to express identity, emotion, character, and relationship to place.", "Prioritize readable expression and gesture; keep the background supportive and avoid distracting overlaps."),
("Editorial & Graphic Layout", ["Swiss Grid","Asymmetric Editorial Grid","Full-Bleed Image","Split-Panel Composition","Modular Grid","Typographic Anchor","Diagonal Split Layout","Inset Detail Panel","Magazine Cover Hierarchy","Poster-Style Central Motif"], "Use for posters, covers, layouts, campaigns, and information-led visuals.", "Create clear hierarchy between hero visual, supporting details, and reserved typography zones; do not invent text unless requested."),
]

def _build_atlas() -> tuple[CompositionFrame, ...]:
    cards = []
    for category, names, use_when, instruction in _FAMILIES:
        for name in names:
            cards.append(CompositionFrame(f"CF-{len(cards)+1:03d}", category, name, use_when, instruction))
    assert len(cards) == 110
    return tuple(cards)

COMPOSITION_FRAMES = _build_atlas()
COMPOSITION_INDEX = {card.id: card for card in COMPOSITION_FRAMES}

def list_frames(category: str | None = None) -> list[dict[str, str]]:
    cards = COMPOSITION_FRAMES
    if category:
        cards = tuple(c for c in cards if category.casefold() in c.category.casefold())
    return [asdict(card) for card in cards]

def get_frame(frame_id: str) -> dict[str, str] | None:
    card = COMPOSITION_INDEX.get(frame_id.upper())
    return asdict(card) if card else None

def select_frames(domain: str, idea: str, limit: int = 18) -> list[dict[str, str]]:
    """Return a compact, deterministic shortlist for the composition agent."""
    text = f"{domain} {idea}".casefold()
    keywords = {
        "product": ("product", "advert", "commercial", "perfume", "عطر", "منتج", "إعلان"),
        "portrait": ("portrait", "person", "character", "face", "شخصية", "وجه", "إنسان"),
        "editorial": ("poster", "graphic", "design", "layout", "brand", "ملصق", "تصميم", "هوية"),
        "motion": ("video", "action", "motion", "dynamic", "فيديو", "حركة", "مشهد"),
        "depth": ("architecture", "interior", "environment", "space", "عمارة", "داخلي", "بيئة"),
    }
    selected_categories = {
        category for category, terms in keywords.items() if any(term in text for term in terms)
    }
    preferred = []
    for card in COMPOSITION_FRAMES:
        category = card.category.casefold()
        include = (
            (category.startswith("product") and "product" in selected_categories)
            or (category.startswith("portrait") and "portrait" in selected_categories)
            or (category.startswith("editorial") and "editorial" in selected_categories)
            or (category.startswith("motion") and "motion" in selected_categories)
            or (category.startswith("depth") and "depth" in selected_categories)
            or category.startswith("balance")
            or category.startswith("framing")
            or category.startswith("lines")
            or category.startswith("space")
            or category.startswith("camera")
            or category.startswith("scale")
        )
        if include:
            preferred.append(card)
    if len(preferred) < limit:
        preferred.extend(card for card in COMPOSITION_FRAMES if card not in preferred)
    return [asdict(card) for card in preferred[:max(1, limit)]]

