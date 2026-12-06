package com.ironpatch.ironsspells.advancement;

import com.mojang.serialization.Codec;
import java.util.Optional;
import net.minecraft.advancements.critereon.ContextAwarePredicate;
import net.minecraft.advancements.critereon.SimpleCriterionTrigger;
import net.minecraft.server.level.ServerPlayer;

/**
 * A parameterless criterion used by the Holy Cross combat advancements.
 *
 * <p>The conditions (a melee hit with the Holy Cross in the main hand, or an
 * 80-damage Divine Smite) are evaluated by {@code HolyCrossAdvancementHandler};
 * this trigger merely records that the condition was met. Two instances are
 * registered, one for each advancement, so their JSON can name a distinct
 * trigger id.</p>
 */
public class HolyCrossTrigger extends SimpleCriterionTrigger<HolyCrossTrigger.Instance> {
    @Override
    public Codec<Instance> codec() {
        return Instance.CODEC;
    }

    public void trigger(ServerPlayer player) {
        this.trigger(player, instance -> true);
    }

    public record Instance() implements SimpleCriterionTrigger.SimpleInstance {
        public static final Instance INSTANCE = new Instance();
        public static final Codec<Instance> CODEC = Codec.unit(INSTANCE);

        @Override
        public Optional<ContextAwarePredicate> player() {
            return Optional.empty();
        }
    }
}
