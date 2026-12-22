package com.codex.pvphud.gui;

import com.codex.pvphud.hud.HudElement;
import com.codex.pvphud.render.RenderUtil;
import com.codex.pvphud.theme.Theme;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.network.chat.Component;

public final class Panel {
    private final String title;
    private final List<ModuleButton> buttons = new ArrayList<>();
    private int x;
    private int y;
    private int width;
    private int viewportHeight;
    private int scrollOffset;
    private boolean scrollbarDragging;
    private int scrollbarDragOffset;
    private int thumbY;
    private int thumbHeight;
    private int trackTop;
    private int trackBottom;
    private java.util.function.Predicate<HudElement> category = element -> true;
    private String lastQuery = "";

    public void setCategory(java.util.function.Predicate<HudElement> category) {
        release();
        this.category = category;
        scrollOffset = 0;
    }

    public Panel(String title, List<HudElement> elements) {
        this.title = title;
        elements.forEach(element -> buttons.add(new ModuleButton(element)));
    }

    public void render(GuiGraphicsExtractor context, Minecraft client, Theme theme, int x, int y, int width, int viewportHeight,
                       int mouseX, int mouseY, String query) {
        this.x = x; this.y = y; this.width = width; this.viewportHeight = Math.max(80, viewportHeight);
        if (!java.util.Objects.equals(lastQuery, query)) { release(); scrollOffset = 0; lastQuery = query; }
        var visible=filtered(query);
        int content=heightOf(visible);
        scrollOffset=Math.clamp(scrollOffset,0,Math.max(0,content-Math.max(1,this.viewportHeight-32)));
        RenderUtil.panel(context, x, y, width, this.viewportHeight, theme);
        context.text(client.font, Component.literal(com.codex.pvphud.gui.UiText.text(title) + " / " + visible.size()), x + 9, y + 8, theme.accent());
        int contentTop = y + 27;
        int contentBottom = y + this.viewportHeight - 5;
        context.enableScissor(x + 2, contentTop, x + width - 2, contentBottom);
        int by = y + 28 - scrollOffset;
        for (ModuleButton button : visible) {
            button.layout(x+5,by,width-10);
            if(by+button.totalHeight()>contentTop&&by<contentBottom)button.render(context, client, theme, x + 5, by, width - 10, mouseX, mouseY);
            by += button.totalHeight() + 4;
        }
        context.disableScissor();
        if (visible.isEmpty()) context.centeredText(client.font, com.codex.pvphud.gui.UiText.component("No matching modules"), x + width / 2, contentTop + 10, theme.mutedText());
        drawScrollbar(context, theme, heightOf(visible), contentTop, contentBottom);
    }

    public boolean click(double mouseX, double mouseY, int button, String query) {
        if (mouseX < x || mouseX >= x + width || mouseY < y + 27 || mouseY >= y + viewportHeight) return false;
        if (button == 0 && contentHeight(query) > viewportHeight - 32
                && mouseX >= x + width - 9 && mouseX < x + width) {
            scrollbarDragging = true;
            scrollbarDragOffset = mouseY >= thumbY && mouseY < thumbY + thumbHeight
                    ? (int) mouseY - thumbY : thumbHeight / 2;
            drag(mouseX, mouseY, query);
            return true;
        }
        for (ModuleButton module : filtered(query)) if (module.click(mouseX, mouseY, button)) return true;
        return false;
    }

    public boolean drag(double mouseX, double mouseY, String query) {
        if (!scrollbarDragging) {
            for (ModuleButton module : buttons) if (module.drag(mouseX)) return true;
            return false;
        }
        int available = trackBottom - trackTop;
        int travel = Math.max(1, available - thumbHeight - 4);
        int target = Math.clamp((int) mouseY - scrollbarDragOffset - trackTop - 2, 0, travel);
        int maximum = Math.max(0, contentHeight(query) - available);
        scrollOffset = Math.round(maximum * target / (float) travel);
        return true;
    }

    public void release() {
        scrollbarDragging = false;
        buttons.forEach(ModuleButton::release);
    }

    public boolean scroll(double mouseX, double mouseY, double verticalAmount, String query) {
        if (mouseX < x || mouseX >= x + width || mouseY < y || mouseY >= y + viewportHeight) return false;
        scrollOffset -= (int) Math.round(verticalAmount * 24.0D);
        clampScroll(query);
        return true;
    }

    private List<ModuleButton> filtered(String query) {
        String needle = query == null ? "" : query.strip().toLowerCase(java.util.Locale.ROOT);
        return buttons.stream().filter(button -> category.test(button.element()))
                .filter(button -> button.element().name().toLowerCase(java.util.Locale.ROOT).contains(needle)).toList();
    }

    private int contentHeight(String query) {
        return heightOf(filtered(query));
    }

    private int heightOf(List<ModuleButton> list){int h=3;for(var button:list)h+=button.totalHeight()+4;return h;}

    private void clampScroll(String query) {
        int available = Math.max(1, viewportHeight - 32);
        int maximum = Math.max(0, contentHeight(query) - available);
        scrollOffset = Math.clamp(scrollOffset, 0, maximum);
    }

    private void drawScrollbar(GuiGraphicsExtractor context, Theme theme, int content, int top, int bottom) {
        trackTop = top;
        trackBottom = bottom;
        int available = bottom - top;
        if (content <= available) {
            scrollbarDragging = false;
            return;
        }
        int trackX = x + width - 4;
        context.fill(trackX - 2, top + 2, trackX + 3, bottom - 2, 0x553B424C);
        thumbHeight = Math.max(16, Math.round(available * (available / (float) content)));
        int maximum = Math.max(1, content - available);
        int travel = Math.max(1, available - thumbHeight - 4);
        thumbY = top + 2 + Math.round(travel * (scrollOffset / (float) maximum));
        context.fill(trackX - 2, thumbY, trackX + 3, thumbY + thumbHeight, theme.accent());
    }
}
