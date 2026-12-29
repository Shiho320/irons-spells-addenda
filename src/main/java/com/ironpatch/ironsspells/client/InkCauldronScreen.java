package com.ironpatch.ironsspells.client;

import com.ironpatch.ironsspells.cauldron.CauldronConfig;
import com.ironpatch.ironsspells.cauldron.InkCauldronMenu;
import com.ironpatch.ironsspells.cauldron.InkRecipes;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.components.Tooltip;
import net.minecraft.client.gui.screens.inventory.AbstractContainerScreen;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;

public final class InkCauldronScreen extends AbstractContainerScreen<InkCauldronMenu> {
    private static final ResourceLocation DISPENSER =
            ResourceLocation.withDefaultNamespace("textures/gui/container/dispenser.png");
    private static final ResourceLocation CANCEL = ResourceLocation.withDefaultNamespace("container/beacon/cancel");
    private static final int[] INK_COLORS = {0xffb4bac5, 0xff55b85c, 0xff5489eb, 0xffb260d4, 0xffeda935};
    private static final int LABEL = 0x404040;
    private static final int PAUSED = 0x932e25;
    private static final int WATER = 0xff3877c4;
    private static final int ACTIVE = 0xff248371;
    private final Button[] targets = new Button[5];
    private final Button[] clear = new Button[2];
    private Button upgrade;
    private Button wash;
    private Button cancel;
    private Button drain;

    public InkCauldronScreen(InkCauldronMenu menu, Inventory inventory, Component title) {
        super(menu, inventory, title);
        imageWidth = 214;
        imageHeight = 226;
        titleLabelX = 9;
        titleLabelY = 11;
        inventoryLabelX = 27;
        inventoryLabelY = 133;
    }

    private static Component text(String key, Object... args) {
        return Component.translatable("container.irons_spells_addenda.thunder_cauldron." + key, args);
    }

    @Override
    protected void init() {
        super.init();
        upgrade = action("upgrade", 0, 108, 6, 48);
        wash = action("wash", 0, 157, 6, 48);
        for (int i = 0; i < targets.length; i++) {
            ItemStack bottle = new ItemStack(InkRecipes.bottle(i));
            targets[i] = icon(text("set_target", bottle.getHoverName()), i + 1, 53 + i * 25, 28, 22, bottle);
        }
        cancel = icon(text("cancel"), 6, 183, 28, 22, ItemStack.EMPTY);
        cancel.setTooltip(Tooltip.create(cancel.getMessage()));
        for (int i = 0; i < clear.length; i++) {
            clear[i] = icon(text(i == 0 ? "clear_input" : "clear_output"), 7 + i, 126, 64 + 20 * i, 18,
                    new ItemStack(Items.GLASS_BOTTLE));
        }
        drain = action("drain", 9, 160, 30, 45);
        drain.setTooltip(Tooltip.create(text("drain_hint")));
        updateButtons();
    }

    private Button action(String key, int id, int x, int y, int width) {
        return addRenderableWidget(Button.builder(text(key), button -> press(id))
                .bounds(leftPos + x, topPos + y, width, 18).build());
    }

    private Button icon(Component label, int id, int x, int y, int size, ItemStack item) {
        return addRenderableWidget(new Button(Button.builder(label, button -> press(id))
                .bounds(leftPos + x, topPos + y, size, size)) {
            @Override
            public void renderString(GuiGraphics graphics, Font font, int color) {
                int left = getX() + (size - 16) / 2;
                int top = getY() + (size - 16) / 2;
                if (item.isEmpty()) {
                    graphics.blitSprite(CANCEL, left, top, 16, 16);
                } else {
                    graphics.renderFakeItem(item, left, top);
                }
            }
        });
    }

    private void press(int id) {
        minecraft.gameMode.handleInventoryButtonClick(menu.containerId, id);
    }

    private void updateButtons() {
        boolean washing = menu.washing();
        upgrade.active = washing;
        wash.active = !washing;
        cancel.visible = !washing;
        cancel.active = menu.target() >= 0;
        drain.visible = washing;
        drain.active = menu.water() > 0;
        for (int i = 0; i < targets.length; i++) {
            targets[i].visible = !washing;
            targets[i].active = i > menu.inkTier(0) && menu.target() != i;
        }
        for (int i = 0; i < clear.length; i++) {
            clear[i].active = menu.canClear(i);
        }
    }

    @Override
    public void render(GuiGraphics graphics, int mouseX, int mouseY, float partialTick) {
        updateButtons();
        super.render(graphics, mouseX, mouseY, partialTick);
        renderTooltip(graphics, mouseX, mouseY);
        if (menu.getCarried().isEmpty()) {
            Component hint = hintAt(mouseX, mouseY);
            if (hint != null) {
                setTooltipForNextRenderPass(hint);
            }
        }
    }

    @Override
    protected void renderBg(GuiGraphics g, float partialTick, int mouseX, int mouseY) {
        g.pose().pushPose();
        g.pose().translate(leftPos, topPos, 0);
        g.fill(2, 0, imageWidth - 2, imageHeight, 0xff000000);
        g.fill(0, 2, imageWidth, imageHeight - 2, 0xff000000);
        g.fill(1, 1, imageWidth - 1, imageHeight - 1, 0xff555555);
        g.fill(1, 1, imageWidth - 3, imageHeight - 3, 0xffffffff);
        g.fill(3, 3, imageWidth - 3, imageHeight - 3, 0xffc6c6c6);
        // Reuse the vanilla tray, including the four-pixel gap before the hotbar.
        g.blit(DISPENSER, 26, 144, 7, 83, 162, 76);
        for (int i = 0; i < InkCauldronMenu.MACHINE_SLOTS; i++) {
            Slot slot = menu.getSlot(i);
            g.blit(DISPENSER, slot.x - 1, slot.y - 1, 7, 83, 18, 18);
            if (i >= InkCauldronMenu.FIRST_PRODUCT) {
                g.fill(slot.x, slot.y + 18, slot.x + 16, slot.y + 20,
                        INK_COLORS[i - InkCauldronMenu.FIRST_PRODUCT]);
            }
        }
        int tab = menu.washing() ? 157 : 108;
        g.fill(tab, 24, tab + 48, 26, ACTIVE);
        if (menu.washing()) {
            gauge(g, 53, 32, 104, menu.water(), menu.waterCapacity(), WATER,
                    menu.water() + " / " + menu.waterCapacity() + " mB");
        } else if (menu.target() >= 0) {
            int x = 53 + 25 * menu.target();
            int color = menu.target() > menu.inkTier(0) ? ACTIVE : 0xffb34234;
            g.renderOutline(x - 1, 27, 24, 24, color);
        }
        for (int tank = 0; tank < 2; tank++) {
            int tier = menu.inkTier(tank);
            int amount = menu.inkAmount(tank);
            gauge(g, 74, 64 + tank * 20, 49, amount, menu.inkCapacity(),
                    tier < 0 ? 0 : INK_COLORS[tier], amount + " mB");
        }
        for (int i = 0; i < menu.parallelism(); i++) {
            int y = progressY(i);
            g.fill(149, y, 205, y + 4, 0xff515151);
            int fill = menu.progress(i) * 54 / 100;
            if (fill > 0) {
                g.fill(150, y + 1, 150 + fill, y + 3, menu.paused() ? 0xffff987e : 0xff58deaa);
            }
        }
        g.pose().popPose();
    }

    private int progressY(int lane) {
        return 64 + (CauldronConfig.MAX_PARALLEL_BATCHES - menu.parallelism()) * 2 + lane * 5;
    }

    private void gauge(GuiGraphics g, int x, int y, int width, int amount, int capacity, int color, String label) {
        g.fill(x, y, x + width, y + 14, 0xff373a41);
        if (capacity > 0 && amount > 0) {
            int fill = Math.clamp((long) amount * (width - 2) / capacity, 1, width - 2);
            g.fill(x + 1, y + 1, x + 1 + fill, y + 13, color);
            g.fill(x + 1, y + 2, x + 1 + fill, y + 13, 0x64000000);
        }
        g.drawCenteredString(font, label, x + width / 2, y + 3, 0xffffff);
    }

    @Override
    protected void renderLabels(GuiGraphics g, int mouseX, int mouseY) {
        g.drawString(font, font.plainSubstrByWidth(title.getString(), 96), titleLabelX, titleLabelY, LABEL, false);
        g.drawString(font, playerInventoryTitle, inventoryLabelX, inventoryLabelY, LABEL, false);
        boolean washing = menu.washing();
        g.drawString(font, text(washing ? "water" : "target"), 9, 35, LABEL, false);
        centered(g, "inputs", 43, 55, LABEL);
        centered(g, "tanks", 99, 55, LABEL);
        centered(g, menu.paused() ? "paused" : "progress", 177, 55, menu.paused() ? PAUSED : LABEL);
        centered(g, "bottles", 89, 98, LABEL);
        centered(g, "products", 176, 96, LABEL);
        if (menu.intermediate()) {
            Component status = text("intermediate");
            g.drawString(font, status, 188 - font.width(status), inventoryLabelY, 0x7d4312, false);
        }
    }

    private void centered(GuiGraphics g, String key, int cx, int y, int color) {
        Component label = text(key);
        g.drawString(font, label, cx - font.width(label) / 2, y, color, false);
    }

    private Component hintAt(int x, int y) {
        if (!menu.washing()) {
            for (int i = 0; i < targets.length; i++) {
                if (targets[i].isHovered()) {
                    return i <= menu.inkTier(0) ? text("invalid", targets[i].getMessage()) : targets[i].getMessage();
                }
            }
        } else if (isHovering(53, 32, 104, 14, x, y)) {
            return text("washes", menu.water() / 250);
        }
        for (int i = 0; i < clear.length; i++) {
            int amount = menu.inkAmount(i);
            if (clear[i].isHovered()) {
                if (amount == 0) {
                    return text("empty");
                }
                return menu.canClear(i) ? text("clear_hint", clear[i].getMessage(), amount / 250, amount % 250)
                        : text("blocked", amount / 250);
            }
            if (isHovering(74, 64 + 20 * i, 49, 14, x, y)) {
                int tier = menu.inkTier(i);
                Component ink = tier < 0 ? text("empty") : InkRecipes.bottle(tier).getDescription();
                return text("tank", ink, amount, menu.inkCapacity());
            }
        }
        for (int i = 0; i < menu.parallelism(); i++) {
            if (isHovering(149, progressY(i), 56, 4, x, y)) {
                return text(menu.paused() ? "paused_batch" : "batch", i + 1, menu.progress(i) + "%");
            }
        }
        if (hoveredSlot != null && !hoveredSlot.hasItem() && hoveredSlot.index < InkCauldronMenu.MACHINE_SLOTS) {
            if (hoveredSlot.index < InkCauldronMenu.INPUT_SLOTS) {
                return materialHint();
            }
            if (hoveredSlot.index == InkCauldronMenu.GLASS) {
                return Items.GLASS_BOTTLE.getDescription();
            }
            return InkRecipes.bottle(hoveredSlot.index - InkCauldronMenu.FIRST_PRODUCT).getDescription();
        }
        return null;
    }

    private Component materialHint() {
        if (menu.washing()) {
            return text("wash_hint");
        }
        int input = menu.inkTier(0);
        int output = menu.inkTier(1);
        if (input >= 0 && input < menu.target()) {
            for (var recipe : InkRecipes.upgrades(minecraft.level, input)) {
                boolean canRecirculate = menu.intermediate() && recipe.outputTier() < output;
                if (recipe.outputTier() > menu.target() || (output >= 0 && recipe.outputTier() != output && !canRecirculate)
                        || recipe.inputAmount() > menu.inkCapacity() || recipe.outputAmount() > menu.inkCapacity()) {
                    continue;
                }
                for (ItemStack reagent : recipe.ingredient().getItems()) {
                    if (recipe.matches(reagent)) {
                        return text("example", recipe.inputAmount(), reagent.getHoverName(),
                                recipe.outputAmount(), InkRecipes.bottle(recipe.outputTier()).getDescription());
                    }
                }
            }
        }
        return text("material");
    }
}
