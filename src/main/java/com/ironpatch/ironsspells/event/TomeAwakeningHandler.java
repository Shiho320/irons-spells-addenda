package com.ironpatch.ironsspells.event;

import com.ironpatch.ironsspells.item.ThunderSpellBook;
import com.ironpatch.ironsspells.registry.ModItems;
import io.redspace.ironsspellbooks.api.spells.ISpellContainer;
import io.redspace.ironsspellbooks.api.spells.ISpellContainerMutable;
import io.redspace.ironsspellbooks.api.spells.SpellSlot;
import io.redspace.ironsspellbooks.registries.ItemRegistry;
import io.redspace.ironsspellbooks.registries.MobEffectRegistry;
import java.util.Optional;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LightningBolt;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.BaseFireBlock;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.event.entity.player.PlayerInteractEvent;
import top.theillusivec4.curios.api.CuriosApi;
import top.theillusivec4.curios.api.SlotContext;
import top.theillusivec4.curios.api.SlotResult;
import top.theillusivec4.curios.api.type.capability.ICuriosItemHandler;

/**
 * Awakens the Copper-Shell Tome into the Thunder Tome.
 *
 * <p>While a Copper-Shell Tome is equipped in the Curios spellbook slot, using an
 * Energized Core on the ground during a thunderstorm consumes the core, calls down
 * a bolt of lightning at the wearer, sets nearby ground alight and replaces the
 * copper tome with the Thunder Tome, and grants the player Iron's Spells' own
 * "Charged" (超负荷) effect for 10 seconds. The behaviour mirrors Iron's Spells'
 * own "Energized Core on a lightning rod" ritual (visual-only bolt, thunder
 * sound, electric sparks, and the same failure message when the sky is calm).</p>
 */
public final class TomeAwakeningHandler {
    /** Radius used for the little ring of fire. */
    private static final int FIRE_RADIUS = 2;
    private static final int MAX_FIRE_BLOCKS = 8;
    /** Duration of the Charged (超负荷) effect granted by the awakening, in ticks. */
    private static final int CHARGED_DURATION_TICKS = 10 * 20;

    private TomeAwakeningHandler() {
    }

    public static void onRightClickBlock(PlayerInteractEvent.RightClickBlock event) {
        Player player = event.getEntity();
        Level level = event.getLevel();
        ItemStack held = event.getItemStack();

        if (!held.is(ItemRegistry.ENERGIZED_CORE.get())) {
            return;
        }
        if (player.isSpectator()) {
            return;
        }

        BlockState clickedState = level.getBlockState(event.getPos());
        // Let Iron's Spells keep its own Energized Core -> lightning rod interaction.
        if (clickedState.is(Blocks.LIGHTNING_ROD)) {
            return;
        }
        // "Right click the ground": only the top face of a non-interactive block.
        if (event.getFace() != Direction.UP || clickedState.getMenuProvider(level, event.getPos()) != null) {
            return;
        }

        Optional<SlotResult> copperTome = CuriosApi.getCuriosInventory(player)
                .flatMap(inventory -> inventory.findFirstCurio(ModItems.COPPER_TOME.get()));
        if (copperTome.isEmpty()) {
            return;
        }

        if (!level.isThundering()) {
            // Exactly Iron's Spells' own "calm sky" feedback for the Energized Core.
            if (!level.isClientSide) {
                player.displayClientMessage(
                        Component.translatable("item.irons_spellbooks.energized_core.failure")
                                .withStyle(ChatFormatting.AQUA),
                        true);
            }
            return;
        }

        // From here on the ritual happens and blocks/items are consumed, so stop the
        // normal block interaction (and Iron's no-op core use) from also running.
        event.setCanceled(true);
        event.setCancellationResult(InteractionResult.SUCCESS);
        if (level.isClientSide) {
            return;
        }

        ICuriosItemHandler inventory = CuriosApi.getCuriosInventory(player).orElse(null);
        if (inventory == null) {
            return;
        }

        transformEquippedTome(inventory, copperTome.get());
        consumeCore(player, event);
        grantChargedEffect(player);
        playAwakeningEffects(level, player);
    }

    /** Grants Iron's Spells' "Charged" (超负荷) effect for a short while. */
    private static void grantChargedEffect(Player player) {
        player.addEffect(new MobEffectInstance(MobEffectRegistry.CHARGED, CHARGED_DURATION_TICKS, 0));
    }

    /**
     * Replaces the equipped copper tome with an awakened one, carrying any spells
     * already inscribed into the copper tome over to the new tome.
     */
    private static void transformEquippedTome(ICuriosItemHandler inventory, SlotResult copperTome) {
        ItemStack awakened = new ItemStack(ModItems.THUNDER_SPELL_BOOK.get());
        carryOverSpells(copperTome.stack(), awakened);

        SlotContext slot = copperTome.slotContext();
        inventory.setEquippedCurio(slot.identifier(), slot.index(), awakened);
    }

    private static void carryOverSpells(ItemStack source, ItemStack target) {
        if (!ISpellContainer.isSpellContainer(source)) {
            return;
        }
        ISpellContainer sourceContainer = ISpellContainer.get(source);
        if (sourceContainer == null || sourceContainer.getActiveSpellCount() <= 0) {
            return;
        }
        ISpellContainerMutable newContainer =
                ISpellContainer.create(ThunderSpellBook.SPELL_SLOTS, true, true).mutableCopy();
        for (SpellSlot slot : sourceContainer.getActiveSpells()) {
            if (slot.getSpell() != null) {
                newContainer.addSpell(slot.getSpell(), slot.getLevel(), true);
            }
        }
        ISpellContainer.set(target, newContainer.toImmutable());
    }

    private static void consumeCore(Player player, PlayerInteractEvent.RightClickBlock event) {
        if (player.getAbilities().instabuild) {
            return;
        }
        ItemStack handStack = player.getItemInHand(event.getHand());
        handStack.shrink(1);
        player.setItemInHand(event.getHand(), handStack);
    }

    private static void playAwakeningEffects(Level level, Player player) {
        Vec3 center = player.position();

        LightningBolt bolt = EntityType.LIGHTNING_BOLT.create(level);
        if (bolt != null) {
            // Visual-only bolt: the ritual must not fry the caster (Iron's Spells also
            // spawns a zero-damage bolt for the lightning-rod staff ritual).
            bolt.setVisualOnly(true);
            bolt.setDamage(0.0F);
            bolt.setPos(center.x, center.y, center.z);
            level.addFreshEntity(bolt);
        }

        level.playSound(null, player.blockPosition(), SoundEvents.TRIDENT_THUNDER.value(),
                SoundSource.PLAYERS, 2.0F, 0.6F);
        if (level instanceof net.minecraft.server.level.ServerLevel serverLevel) {
            serverLevel.sendParticles(ParticleTypes.ELECTRIC_SPARK,
                    center.x, center.y + 1.0, center.z, 60, 0.4, 0.8, 0.4, 0.12);
        }

        igniteGround(level, player);
    }

    private static void igniteGround(Level level, Player player) {
        BlockPos origin = player.blockPosition();
        int placed = 0;
        for (BlockPos pos : BlockPos.betweenClosed(
                origin.offset(-FIRE_RADIUS, -1, -FIRE_RADIUS),
                origin.offset(FIRE_RADIUS, 1, FIRE_RADIUS))) {
            if (placed >= MAX_FIRE_BLOCKS) {
                break;
            }
            if (pos.equals(origin)) {
                continue;
            }
            BlockPos immutable = pos.immutable();
            if (!level.isEmptyBlock(immutable)) {
                continue;
            }
            if (BaseFireBlock.canBePlacedAt(level, immutable, Direction.UP)) {
                level.setBlockAndUpdate(immutable, BaseFireBlock.getState(level, immutable));
                placed++;
            }
        }
    }
}
