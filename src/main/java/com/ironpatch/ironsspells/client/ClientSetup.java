package com.ironpatch.ironsspells.client;

import com.ironpatch.ironsspells.IronsSpellsAddenda;
import com.ironpatch.ironsspells.registry.ModItems;
import com.ironpatch.ironsspells.registry.ModMachines;
import io.redspace.ironsspellbooks.render.ClientStaffItemExtensions;
import io.redspace.ironsspellbooks.render.SpellBookCurioRenderer;
import net.minecraft.client.Minecraft;
import net.minecraft.resources.ResourceLocation;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.fml.event.lifecycle.FMLClientSetupEvent;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import net.neoforged.neoforge.client.event.ModelEvent;
import net.neoforged.neoforge.client.event.RegisterMenuScreensEvent;
import net.neoforged.neoforge.client.extensions.common.RegisterClientExtensionsEvent;
import top.theillusivec4.curios.api.client.CuriosRendererRegistry;

/**
 * Client-only setup.
 *
 * <p>Iron's Spells renders its spell books on the player while they are equipped
 * in the Curios spellbook slot via {@link SpellBookCurioRenderer}. Iron only
 * registers that renderer for its own spell book items, so the two tomes from
 * this addon have to register it themselves.</p>
 *
 * <p>The wreaths follow Create's engineer-goggles pattern instead of an armor
 * layer: a small 3D model is rendered at the humanoid head pivot for both the
 * helmet slot and Curios' head slot.  The helmet path is a render layer, so it
 * runs inside the entity transform exactly like the Curios layer.</p>
 *
 * <p>The gleaming gold crown uses the same Curios head-pivot path through
 * {@link CrownCurioRenderer}; its two open bands are drawn by
 * {@link CrownHeadModel} from the crown's 96x96 head texture.</p>
 */
@EventBusSubscriber(modid = IronsSpellsAddenda.MOD_ID, bus = EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
public final class ClientSetup {
    static final ResourceLocation WREATH_HEAD_TEXTURE =
            ResourceLocation.fromNamespaceAndPath(IronsSpellsAddenda.MOD_ID, "textures/models/wreath_head.png");
    static final ResourceLocation MAGIC_WREATH_HEAD_TEXTURE =
            ResourceLocation.fromNamespaceAndPath(IronsSpellsAddenda.MOD_ID, "textures/models/magic_wreath_head.png");
    static final ResourceLocation GLEAMING_GOLD_CROWN_TEXTURE =
            ResourceLocation.fromNamespaceAndPath(
                    IronsSpellsAddenda.MOD_ID, "textures/models/gleaming_gold_crown.png");
    static final ResourceLocation EMBER_CROWN_TEXTURE =
            ResourceLocation.fromNamespaceAndPath(
                    IronsSpellsAddenda.MOD_ID, "textures/models/ember_crown.png");
    static final ResourceLocation FROST_CROWN_TEXTURE =
            ResourceLocation.fromNamespaceAndPath(
                    IronsSpellsAddenda.MOD_ID, "textures/models/frost_crown.png");
    static final ResourceLocation SYLVAN_CROWN_TEXTURE =
            ResourceLocation.fromNamespaceAndPath(
                    IronsSpellsAddenda.MOD_ID, "textures/models/sylvan_crown.png");
    static final ResourceLocation THUNDER_CROWN_TEXTURE =
            ResourceLocation.fromNamespaceAndPath(
                    IronsSpellsAddenda.MOD_ID, "textures/models/thunder_crown.png");
    static final ResourceLocation HOLY_GOLD_CROWN_TEXTURE =
            ResourceLocation.fromNamespaceAndPath(
                    IronsSpellsAddenda.MOD_ID, "textures/models/holy_gold_crown.png");
    static final ResourceLocation EVOKER_CROWN_TEXTURE =
            ResourceLocation.fromNamespaceAndPath(
                    IronsSpellsAddenda.MOD_ID, "textures/models/evoker_crown.png");
    static final ResourceLocation WATCHER_CROWN_TEXTURE =
            ResourceLocation.fromNamespaceAndPath(
                    IronsSpellsAddenda.MOD_ID, "textures/models/watcher_crown.png");
    static final ResourceLocation FALLEN_ANGEL_CROWN_TEXTURE =
            ResourceLocation.fromNamespaceAndPath(
                    IronsSpellsAddenda.MOD_ID, "textures/models/fallen_angel_crown.png");

    private static WreathHeadModel wreathHeadModel;
    private static WreathHeadModel magicWreathHeadModel;

    private ClientSetup() {
    }

    @SubscribeEvent
    public static void registerMenuScreens(RegisterMenuScreensEvent event) {
        event.register(ModMachines.MENU.get(), InkCauldronScreen::new);
    }

    @SubscribeEvent
    public static void registerLayerDefinitions(EntityRenderersEvent.RegisterLayerDefinitions event) {
        event.registerLayerDefinition(WreathHeadModel.LAYER, WreathHeadModel::createBodyLayer);
    }

    /** The Nameless Grimoire needs a thick open-book HEAD model on lecterns. */
    @SubscribeEvent
    public static void registerBlockEntityRenderers(EntityRenderersEvent.RegisterRenderers event) {
        event.registerBlockEntityRenderer(
                BlockEntityType.LECTERN, NamelessGrimoireLecternRenderer::new);
    }

    /** The item shells delegate to renderers that look up these baked bodies. */
    @SubscribeEvent
    public static void registerAdditionalModels(ModelEvent.RegisterAdditional event) {
        event.register(WreathStaffRenderer.BODY_MODEL);
        event.register(WreathStaffRenderer.SAKURA_BODY_MODEL);
        event.register(EnderScepterRenderer.BODY_MODEL);
        event.register(EvocationStaffRenderer.BODY_MODEL);
        event.register(DeepseekStaffRenderer.BODY_MODEL);
        event.register(GptStaffRenderer.BODY_MODEL);
        event.register(GeminiStaffRenderer.BODY_MODEL);
    }

    @SubscribeEvent
    public static void onClientSetup(FMLClientSetupEvent event) {
        event.enqueueWork(() -> {
            CuriosRendererRegistry.register(ModItems.COPPER_TOME.get(), SpellBookCurioRenderer::new);
            CuriosRendererRegistry.register(ModItems.THUNDER_SPELL_BOOK.get(), SpellBookCurioRenderer::new);
            CuriosRendererRegistry.register(
                    ModItems.WREATH.get(), () -> new WreathCurioRenderer(false, WREATH_HEAD_TEXTURE));
            CuriosRendererRegistry.register(
                    ModItems.MAGIC_WREATH.get(), () -> new WreathCurioRenderer(true, MAGIC_WREATH_HEAD_TEXTURE));
            CuriosRendererRegistry.register(
                    ModItems.GLEAMING_GOLD_CROWN.get(),
                    () -> new CrownCurioRenderer(GLEAMING_GOLD_CROWN_TEXTURE));
            CuriosRendererRegistry.register(
                    ModItems.EMBER_CROWN.get(),
                    () -> new CrownCurioRenderer(EMBER_CROWN_TEXTURE));
            CuriosRendererRegistry.register(
                    ModItems.FROST_CROWN.get(),
                    () -> new CrownCurioRenderer(FROST_CROWN_TEXTURE));
            CuriosRendererRegistry.register(
                    ModItems.SYLVAN_CROWN.get(),
                    () -> new CrownCurioRenderer(SYLVAN_CROWN_TEXTURE));
            CuriosRendererRegistry.register(
                    ModItems.THUNDER_CROWN.get(),
                    () -> new CrownCurioRenderer(THUNDER_CROWN_TEXTURE));
            CuriosRendererRegistry.register(
                    ModItems.HOLY_GOLD_CROWN.get(),
                    () -> new CrownCurioRenderer(HOLY_GOLD_CROWN_TEXTURE));
            CuriosRendererRegistry.register(
                    ModItems.EVOKER_CROWN.get(),
                    () -> new CrownCurioRenderer(EVOKER_CROWN_TEXTURE));
            CuriosRendererRegistry.register(
                    ModItems.WATCHER_CROWN.get(),
                    () -> new CrownCurioRenderer(WATCHER_CROWN_TEXTURE));
            CuriosRendererRegistry.register(
                    ModItems.FALLEN_ANGEL_CROWN.get(),
                    () -> new CrownCurioRenderer(FALLEN_ANGEL_CROWN_TEXTURE));
        });
    }

    /**
     * Bakes the wreath layer lazily.  {@code FMLClientSetupEvent} can run before
     * {@link EntityRenderersEvent.RegisterLayerDefinitions}, so baking there
     * throws "No model for layer ..."; the first render is safely after all layer
     * definitions have been collected.
     */
    static WreathHeadModel headModel(boolean magic) {
        if (magic) {
            if (magicWreathHeadModel == null) {
                magicWreathHeadModel = new WreathHeadModel(
                        Minecraft.getInstance().getEntityModels().bakeLayer(WreathHeadModel.LAYER));
            }
            return magicWreathHeadModel;
        }
        if (wreathHeadModel == null) {
            wreathHeadModel = new WreathHeadModel(
                    Minecraft.getInstance().getEntityModels().bakeLayer(WreathHeadModel.LAYER));
        }
        return wreathHeadModel;
    }

    /** The wreath skins share their renderer and inherit Iron's staff arm pose. */
    @SubscribeEvent
    public static void registerClientExtensions(RegisterClientExtensionsEvent event) {
        ClientStaffItemExtensions staffPose = new ClientStaffItemExtensions();
        event.registerItem(staffPose, ModItems.HOLY_CROSS.get());
        event.registerItem(new EvocationStaffClientExtensions(), ModItems.EVOCATION_STAFF.get());
        event.registerItem(new WreathStaffClientExtensions(),
                ModItems.WREATH_STAFF.get(), ModItems.SAKURA_WREATH_STAFF.get());
        event.registerItem(new EnderScepterClientExtensions(), ModItems.ENDER_SCEPTER.get());
        event.registerItem(new DeepseekStaffClientExtensions(), ModItems.DEEPSEEK_STAFF.get());
        event.registerItem(new GptStaffClientExtensions(), ModItems.GPT_STAFF.get());
        event.registerItem(new GeminiStaffClientExtensions(), ModItems.GEMINI_STAFF.get());
    }
}
