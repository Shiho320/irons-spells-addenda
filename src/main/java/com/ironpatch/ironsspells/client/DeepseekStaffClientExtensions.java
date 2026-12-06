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
public final class DeepseekStaffClientExtensions extends ClientStaffItemExtensions {
    private static DeepseekStaffRenderer renderer;

    @SubscribeEvent
    public static void onModelsBaked(ModelEvent.BakingCompleted event) {
        // The next render resolves the body and its sprite UVs from the rebuilt atlas.
        renderer = null;
    }

    @Override
    public BlockEntityWithoutLevelRenderer getCustomRenderer() {
        if (renderer == null) {
            renderer = new DeepseekStaffRenderer(Minecraft.getInstance());
        }
        return renderer;
    }
}
