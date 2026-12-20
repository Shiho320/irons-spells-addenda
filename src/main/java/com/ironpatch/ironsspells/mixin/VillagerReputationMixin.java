package com.ironpatch.ironsspells.mixin;

import com.ironpatch.ironsspells.registry.ModAttributes;
import com.llamalad7.mixinextras.injector.ModifyExpressionValue;
import net.minecraft.world.entity.npc.Villager;
import net.minecraft.world.entity.player.Player;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

/**
 * Adds the wearer's {@link ModAttributes#VILLAGER_REPUTATION} to the reputation
 * a villager uses when updating special prices.
 *
 * <p>Same injection point as Artifacts' VillagerMixin: intercept the
 * {@code getPlayerReputation(player)} call inside
 * {@code updateSpecialPrices(player)} and add the custom attribute. This keeps
 * the effect on villager trade prices only, matching the Villager Hat
 * reference.</p>
 */
@Mixin(Villager.class)
public abstract class VillagerReputationMixin {
    @ModifyExpressionValue(
            method = "updateSpecialPrices(Lnet/minecraft/world/entity/player/Player;)V",
            at = @At(
                    value = "INVOKE",
                    target = "Lnet/minecraft/world/entity/npc/Villager;getPlayerReputation(Lnet/minecraft/world/entity/player/Player;)I"))
    private int ironsSpellsAddenda$addCrownReputation(int original, Player player) {
        return original + (int) player.getAttributeValue(ModAttributes.VILLAGER_REPUTATION);
    }
}
