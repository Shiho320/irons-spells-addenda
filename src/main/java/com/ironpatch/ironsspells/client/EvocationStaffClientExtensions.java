package com.ironpatch.ironsspells.client;

import io.redspace.ironsspellbooks.render.ClientStaffItemExtensions;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.BlockEntityWithoutLevelRenderer;

/** Keeps Iron's casting pose while supplying a single renderer for the grimoire. */
final class EvocationStaffClientExtensions extends ClientStaffItemExtensions {
    private EvocationStaffRenderer renderer;

    @Override
    public BlockEntityWithoutLevelRenderer getCustomRenderer() {
        if (renderer == null) {
            renderer = new EvocationStaffRenderer(Minecraft.getInstance());
        }
        return renderer;
    }
}
