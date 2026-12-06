package com.ironpatch.ironsspells.client;

import io.redspace.ironsspellbooks.render.ClientStaffItemExtensions;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.BlockEntityWithoutLevelRenderer;

/**
 * Client extension for the code-driven Wreath Staff.
 *
 * <p>Extends Iron's {@link ClientStaffItemExtensions} so the staff keeps the
 * regular staff arm pose, and only adds the custom renderer entry point.  The
 * renderer is cached: {@code getCustomRenderer()} is called on every render
 * pass, and rebuilding the baked body lookup / crystal layer every frame would
 * be wasteful (see the "cache renderer/model" checklist item in
 * {@code code_driven_staff_models.md}).</p>
 */
public final class WreathStaffClientExtensions extends ClientStaffItemExtensions {
    private BlockEntityWithoutLevelRenderer renderer;

    @Override
    public BlockEntityWithoutLevelRenderer getCustomRenderer() {
        if (this.renderer == null) {
            Minecraft minecraft = Minecraft.getInstance();
            this.renderer = new WreathStaffRenderer(minecraft.getItemRenderer());
        }
        return this.renderer;
    }
}
