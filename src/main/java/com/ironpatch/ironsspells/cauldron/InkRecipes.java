package com.ironpatch.ironsspells.cauldron;

import com.google.common.collect.ImmutableListMultimap;
import com.google.common.collect.MapMaker;
import io.redspace.ironsspellbooks.api.registry.SpellRegistry;
import io.redspace.ironsspellbooks.api.spells.ISpellContainer;
import io.redspace.ironsspellbooks.api.spells.SpellData;
import io.redspace.ironsspellbooks.api.spells.SpellRarity;
import io.redspace.ironsspellbooks.config.ServerConfigs;
import io.redspace.ironsspellbooks.item.InkItem;
import io.redspace.ironsspellbooks.recipe_types.alchemist_cauldron.BrewAlchemistCauldronRecipe;
import io.redspace.ironsspellbooks.registries.ItemRegistry;
import io.redspace.ironsspellbooks.registries.RecipeRegistry;
import java.util.Collection;
import java.util.Comparator;
import java.util.List;
import java.util.Map;
import net.minecraft.core.component.DataComponents;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.PotionItem;
import net.minecraft.world.item.crafting.Ingredient;
import net.minecraft.world.item.crafting.RecipeHolder;
import net.minecraft.world.item.crafting.RecipeManager;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.material.Fluid;
import net.neoforged.neoforge.capabilities.Capabilities;
import net.neoforged.neoforge.fluids.FluidStack;

/** Adapts the five Iron's ink grades and the subset of brewing recipes the machine can represent. */
public final class InkRecipes {
    // Iron's 3.16.5 uses a literal in AlchemistCauldronTile, not a recipe field or public constant.
    public static final int BREW_TICKS = 100;
    private static final SpellRarity[] RARITIES = SpellRarity.values();

    // In 1.21.1 both datapack reloads and client recipe sync replace the immutable values view.
    // Weak identity keys keep the two sides separate and let obsolete snapshots be collected.
    private static final Map<Collection<RecipeHolder<?>>, ImmutableListMultimap<Integer, Upgrade>> CACHE =
            new MapMaker().weakKeys().makeMap();

    private InkRecipes() {
    }

    public static Item bottle(int tier) {
        return InkItem.getInkForRarity(RARITIES[tier]);
    }

    public static Fluid fluid(int tier) {
        return InkItem.getInkForRarity(RARITIES[tier]).fluid().value();
    }

    public static int tier(Fluid fluid) {
        for (int tier = 0; tier < RARITIES.length; tier++) {
            if (fluid == fluid(tier)) {
                return tier;
            }
        }
        return -1;
    }

    public static int tier(ItemStack stack) {
        if (stack.getItem() instanceof InkItem ink) {
            int tier = ink.getRarity().ordinal();
            if (ink == bottle(tier)) {
                return tier;
            }
        }
        return -1;
    }

    public static boolean isScroll(ItemStack stack) {
        return stack.is(ItemRegistry.SCROLL.get());
    }

    public static int scrollTier(ItemStack stack) {
        if (!isScroll(stack)) {
            return -1;
        }
        ISpellContainer spells = ISpellContainer.get(stack);
        if (spells == null || spells.isEmpty()) {
            return -1;
        }
        SpellData first = spells.getSpellAtIndex(0);
        if (first == null || first.getLevel() <= 0 || first.getSpell() == SpellRegistry.none()) {
            return -1;
        }
        return first.getSpell().getRarity(first.getLevel()).ordinal();
    }

    public static double recycleChance() {
        var chance = ServerConfigs.SCROLL_RECYCLE_CHANCE;
        return ServerConfigs.SPEC.isLoaded() ? chance.get() : chance.getDefault();
    }

    public static boolean isMaterial(Level level, ItemStack stack) {
        for (Upgrade upgrade : recipes(level).values()) {
            if (upgrade.matches(stack)) {
                return true;
            }
        }
        return false;
    }

    public static List<Upgrade> upgrades(Level level, int inputTier) {
        return recipes(level).get(inputTier);
    }

    private static ImmutableListMultimap<Integer, Upgrade> recipes(Level level) {
        RecipeManager manager = level.getRecipeManager();
        return CACHE.computeIfAbsent(manager.getRecipes(), ignored -> index(manager));
    }

    private static ImmutableListMultimap<Integer, Upgrade> index(RecipeManager manager) {
        var entries = ImmutableListMultimap.<Integer, Upgrade>builder();
        var recipes = manager.getAllRecipesFor(RecipeRegistry.ALCHEMIST_CAULDRON_BREW_TYPE.get());
        for (var holder : recipes.stream().sorted(Comparator.comparing(RecipeHolder::id)).toList()) {
            BrewAlchemistCauldronRecipe recipe = holder.value();
            List<FluidStack> results = recipe.results();
            if (results.size() != 1 || recipe.byproduct().isPresent() || recipe.reagent().isEmpty()) {
                continue;
            }
            FluidStack input = recipe.fluidIn();
            FluidStack output = results.getFirst();
            if (input.isEmpty() || output.isEmpty() || !input.isComponentsPatchEmpty() || !output.isComponentsPatchEmpty()) {
                continue;
            }
            int from = tier(input.getFluid());
            int to = tier(output.getFluid());
            if (from < 0 || to <= from) {
                continue;
            }
            entries.put(from, new Upgrade(input.getAmount(), recipe.reagent(), to, output.getAmount(),
                    BREW_TICKS, holder.id()));
        }
        return entries.build();
    }

    public record Upgrade(int inputAmount, Ingredient ingredient, int outputTier, int outputAmount,
                          int ticks, ResourceLocation id) {
        public boolean matches(ItemStack stack) {
            // Check the actual stack, not one arbitrary member of a possibly mixed ingredient tag.
            return !stack.isEmpty() && ingredient.test(stack) && !stack.hasCraftingRemainingItem()
                    && !(stack.getItem() instanceof PotionItem) && !(stack.getItem() instanceof InkItem)
                    && !stack.has(DataComponents.CONTAINER) && !stack.has(DataComponents.BUNDLE_CONTENTS)
                    && stack.getCapability(Capabilities.FluidHandler.ITEM) == null
                    && stack.getCapability(Capabilities.ItemHandler.ITEM) == null;
        }
    }
}
