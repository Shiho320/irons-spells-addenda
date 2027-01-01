package com.ironpatch.ironsspells;

import com.ironpatch.ironsspells.cauldron.CauldronConfig;
import com.ironpatch.ironsspells.compat.IronCompat;
import com.ironpatch.ironsspells.event.CrownImmunityHandler;
import com.ironpatch.ironsspells.event.FallenAngelCrownHandler;
import com.ironpatch.ironsspells.event.HolyCrossAdvancementHandler;
import com.ironpatch.ironsspells.event.HolyCrossLevelHandler;
import com.ironpatch.ironsspells.event.NamelessGrimoireLecternHandler;
import com.ironpatch.ironsspells.event.TomeAwakeningHandler;
import com.ironpatch.ironsspells.event.VoidEchoConversionHandler;
import com.ironpatch.ironsspells.event.WatcherCrownHandler;
import com.ironpatch.ironsspells.registry.ModAttributes;
import com.ironpatch.ironsspells.registry.ModCreativeTabs;
import com.ironpatch.ironsspells.registry.ModItems;
import com.ironpatch.ironsspells.registry.ModMachines;
import com.ironpatch.ironsspells.registry.ModTriggers;
import com.mojang.logging.LogUtils;
import net.minecraft.resources.ResourceLocation;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModContainer;
import net.neoforged.fml.common.Mod;
import net.neoforged.fml.config.ModConfig;
import net.neoforged.neoforge.common.NeoForge;
import org.slf4j.Logger;

/**
 * Iron's Spells: Addenda - an addon for Iron's Spells 'n Spellbooks.
 *
 * <p>Current content: the Copper-Shell Tome (crafting base), the Thunder Tome it
 * awakens into during a thunderstorm, the Holy Cross holy-school staff with its
 * Holy Gold Ingot / Golden Cross components, the wearable Wreath / Magic
 * Wreath, the Ender Scepter, the evocation-school Nameless Grimoire / Grimoire
 * Staff, the High Seal crafting material, the 0.4.2 eight-school collection
 * advancements, and the 0.4.3 AI-tan staves with their shared Weave Staff
 * Blank. 1.0.0 renames the mod id to {@code irons_spells_addenda}.</p>
 */
@Mod(IronsSpellsAddenda.MOD_ID)
public final class IronsSpellsAddenda {
    public static final String MOD_ID = "irons_spells_addenda";
    public static final Logger LOGGER = LogUtils.getLogger();

    public IronsSpellsAddenda(IEventBus modEventBus, ModContainer modContainer) {
        modContainer.registerConfig(ModConfig.Type.SERVER, CauldronConfig.SPEC);
        ModMachines.register(modEventBus);
        ModItems.register(modEventBus);
        ModCreativeTabs.register(modEventBus);
        ModTriggers.register(modEventBus);
        ModAttributes.register(modEventBus);
        modEventBus.addListener(ModCreativeTabs::addToIronsTabs);

        NeoForge.EVENT_BUS.addListener(TomeAwakeningHandler::onRightClickBlock);
        NeoForge.EVENT_BUS.addListener(NamelessGrimoireLecternHandler::onRightClickBlock);
        HolyCrossLevelHandler.register(NeoForge.EVENT_BUS);
        NeoForge.EVENT_BUS.addListener(HolyCrossAdvancementHandler::onLivingDamagePost);
        NeoForge.EVENT_BUS.addListener(CrownImmunityHandler::onLivingIncomingDamage);
        NeoForge.EVENT_BUS.addListener(VoidEchoConversionHandler::onEntityTick);
        NeoForge.EVENT_BUS.addListener(WatcherCrownHandler::onPlayerTick);
        NeoForge.EVENT_BUS.addListener(WatcherCrownHandler::onMobEffectApplicable);
        NeoForge.EVENT_BUS.addListener(FallenAngelCrownHandler::onLivingDamagePost);
        LOGGER.info("Iron's Spells: Addenda loaded (Iron's compatibility: {})",
                IronCompat.versionLabel());
    }

    public static ResourceLocation id(String path) {
        return ResourceLocation.fromNamespaceAndPath(MOD_ID, path);
    }
}
