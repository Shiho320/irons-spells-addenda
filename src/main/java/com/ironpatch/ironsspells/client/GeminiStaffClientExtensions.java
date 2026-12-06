package com.ironpatch.ironsspells.client;

import com.ironpatch.ironsspells.IronsSpellsAddenda;
import io.redspace.ironsspellbooks.render.ClientStaffItemExtensions;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.BlockEntityWithoutLevelRenderer;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ModelEvent;

@EventBusSubscriber(modid = IronsSpellsAddenda.MOD_ID, bus = EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
public final class GeminiStaffClientExtensions extends ClientStaffItemExtensions {
    private static GeminiStaffRenderer renderer;

    @SubscribeEvent
    public static void onModelsBaked(ModelEvent.BakingCompleted event) {
        renderer = null;
    }

    @Override
    public BlockEntityWithoutLevelRenderer getCustomRenderer() {
        if (renderer == null) {
            renderer = new GeminiStaffRenderer(Minecraft.getInstance());
        }
        return renderer;
    }
}
