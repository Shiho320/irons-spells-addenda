package com.ironpatch.ironsspells.cauldron;

import com.ironpatch.ironsspells.IronsSpellsAddenda;
import java.util.Arrays;
import java.util.List;
import java.util.function.IntConsumer;
import java.util.function.IntPredicate;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemStack;

/** Oldest batch first. Ingredients remain in their slots until a batch finishes. */
final class InkBatches {
    private static final ResourceLocation WASH = IronsSpellsAddenda.id("wash_scroll");
    private final int[] elapsed = new int[CauldronConfig.MAX_PARALLEL_BATCHES];
    private final int[] washSlots = new int[elapsed.length];
    private ResourceLocation recipe;
    private int together;
    private int finished;

    boolean active() {
        return elapsed[0] > 0 || finished > 0;
    }

    int progress(int slot) {
        return elapsed[slot] * 100 / InkRecipes.BREW_TICKS;
    }

    ResourceLocation recipeId() {
        return active() ? recipe : null;
    }

    void reset() {
        recipe = null;
        together = finished = 0;
        Arrays.fill(elapsed, 0);
    }

    void forgetScrolls(int slot) {
        if (WASH.equals(recipe)) {
            for (int i = 0; i < washSlots.length; i++) {
                if (washSlots[i] == slot) {
                    washSlots[i] = -1;
                }
            }
        }
    }

    boolean advanceWashes(int limit, IntPredicate reserve, IntConsumer finish) {
        boolean wasActive = active();
        if (!WASH.equals(recipe)) {
            reset();
            recipe = WASH;
        }
        // Keep each clock attached to its original scroll, even when an earlier slot changes.
        int count = 0;
        for (int i = 0; i < elapsed.length && elapsed[i] > 0 && count < limit; i++) {
            int slot = washSlots[i];
            if (slot >= 0 && slot < InkCauldronMenu.INPUT_SLOTS && reserve.test(slot)) {
                washSlots[count] = slot;
                elapsed[count++] = elapsed[i];
            }
        }
        for (int slot = 0; slot < InkCauldronMenu.INPUT_SLOTS && count < limit; slot++) {
            while (count < limit && reserve.test(slot)) {
                washSlots[count] = slot;
                elapsed[count++] = 0;
            }
        }
        int done = advance(WASH, count, InkRecipes.BREW_TICKS, false);
        for (int i = 0; i < done; i++) {
            finish.accept(washSlots[i]);
        }
        // advance() already compacted the matching clocks.
        System.arraycopy(washSlots, done, washSlots, 0, count - done);
        return wasActive || count > 0;
    }

    int advance(ResourceLocation id, int available, int ticks, boolean wholeTank) {
        int group = wholeTank ? available : 0;
        if (!id.equals(recipe) || together != group) {
            reset();
            recipe = id;
            together = group;
        }
        int count = Math.min(available - finished, CauldronConfig.PARALLEL_BATCHES.get());
        int done = 0;
        for (int i = 0; i < count; i++) {
            int next = elapsed[i] + 1;
            if (next >= ticks) {
                done++;
            } else {
                elapsed[i - done] = next;
            }
        }
        Arrays.fill(elapsed, count - done, elapsed.length, 0);
        if (wholeTank) {
            // With fewer lanes than batches, retain only work credit. No fluids or
            // reagents leave the machine until the entire input can change grade.
            finished += done;
            if (finished < together) {
                return 0;
            }
            reset();
            return available;
        }
        return done;
    }

    void save(CompoundTag tag) {
        if (active()) {
            tag.putString("BatchRecipe", recipe.toString());
            tag.putIntArray("BatchTicks", elapsed.clone());
            tag.putInt("BatchGroup", together);
            tag.putInt("BatchFinished", finished);
            if (WASH.equals(recipe)) {
                tag.putIntArray("WashSlots", washSlots.clone());
            }
        }
    }

    void load(CompoundTag tag, List<ItemStack> items) {
        reset();
        int[] saved = tag.getIntArray("BatchTicks");
        recipe = ResourceLocation.tryParse(tag.getString("BatchRecipe"));
        if (recipe != null && saved.length == elapsed.length) {
            together = Math.clamp(tag.getInt("BatchGroup"), 0, InkCauldronMenu.INPUT_SLOTS * 64);
            finished = Math.clamp(tag.getInt("BatchFinished"), 0, Math.max(0, together - 1));
            int[] slots = tag.getIntArray("WashSlots");
            for (int i = 0; i < saved.length; i++) {
                int limit = i == 0 ? InkRecipes.BREW_TICKS - 1 : elapsed[i - 1];
                elapsed[i] = Math.clamp(saved[i], 0, limit);
                washSlots[i] = i < slots.length ? slots[i] : -1;
            }
            // The single-lane format always washed the first usable scroll.
            if (WASH.equals(recipe) && !tag.contains("WashSlots")) {
                for (int slot = 0; slot < InkCauldronMenu.INPUT_SLOTS; slot++) {
                    if (InkRecipes.scrollTier(items.get(slot)) >= 0) {
                        washSlots[0] = slot;
                        break;
                    }
                }
            }
        }
    }
}
