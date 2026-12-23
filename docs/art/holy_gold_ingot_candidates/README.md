# Holy Gold Ingot candidates

These are two independent 16×16 item-icon candidates for the Holy Gold Ingot.
**Candidate A (Faceted Holy Light) was adopted as the shipped 1.1.1 icon**:
`src/main/resources/assets/irons_spells_addenda/textures/item/holy_gold_ingot.png`
and `docs/preview/holy_gold_ingot_icon.png` are pixel-identical to
`holy_gold_ingot_candidate_a.png` and its preview. Candidate B remains an alternate.

The item is a pure crafting material in the holy-cross chain. Both icons keep a
single diagonal forged ingot silhouette, transparent background, and a pale
holy-gold material language.

- `holy_gold_ingot_candidate_a.png` — **Faceted Holy Light**. The silhouette
  and bevels match the gold ingots in the [recipe reference](../holy_cross/reference_holy_gold_ingot_recipe.png).
  The entire long side shifts from amethyst through lilac and periwinkle
  to arcane blue. Peach and pearl highlights blend the reflection into
  the pale gold top and short end. The lower rim picks up muted violet
  and blue tones from the side.
- `holy_gold_ingot_candidate_b.png` — **Cast-Band Holy Gold**. Flatter horizontal
  cast bands, a short milk-white ridge, and a heavier warm shadow.

The `*_preview.png` files are 256×256 nearest-neighbor enlargements for quick
comparison. Neither candidate contains a cross, gem, orb, glow halo, text, or
background.

Generation is reproducible with:

```powershell
python tools/generate_holy_gold_ingot_candidates.py
```
