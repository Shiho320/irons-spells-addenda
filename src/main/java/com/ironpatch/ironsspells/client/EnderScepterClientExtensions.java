package com.ironpatch.ironsspells.client;

import io.redspace.ironsspellbooks.render.ClientStaffItemExtensions;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.BlockEntityWithoutLevelRenderer;

/**
 * Client extension for the code-driven Ender Scepter.
 *
 * <p>Extends Iron's {@link ClientStaffItemExtensions} so the staff keeps the
 * regular staff arm pose; the renderer itself is cached because
 * {@code getCustomRenderer()} is queried every frame.</p>
 */
public final class EnderScepterClientExtensions extends ClientStaffItemExtensions {
    private BlockEntityWithoutLevelRenderer renderer;

    @Override
    public BlockEntityWithoutLevelRenderer getCustomRenderer() {
        if (this.renderer == null) {
            this.renderer = new EnderScepterRenderer(Minecraft.getInstance().getItemRenderer());
        }
        return this.renderer;
    }
}
