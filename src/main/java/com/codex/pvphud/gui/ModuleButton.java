package com.codex.pvphud.gui;

import com.codex.pvphud.animation.Animation;
import com.codex.pvphud.animation.Easing;
import com.codex.pvphud.hud.HudElement;
import com.codex.pvphud.hud.FeatureModule;
import com.codex.pvphud.render.RenderUtil;
import com.codex.pvphud.render.RoundedRenderer;
import com.codex.pvphud.theme.Theme;
import java.util.List;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.network.chat.Component;

public final class ModuleButton {
    private final HudElement element;
    private final List<SettingComponent> settings;
    private final Animation hoverMotion = new Animation(0, 130, Easing.OUT_CUBIC);
    private final Animation toggleMotion = new Animation(0, 150, Easing.OUT_CUBIC);
    private final Animation expansion = new Animation(0, 180, Easing.OUT_CUBIC);
    private int x;
    private int y;
    private int width;
    private boolean expanded;
    private int renderedHeight = 24;
    private SettingComponent dragging;

    public ModuleButton(HudElement element) {
        this.element = element;
        var controls = new java.util.ArrayList<SettingComponent>();
        controls.add(new SettingComponent.Toggle(element));
        if (element instanceof FeatureModule feature) {
            if (feature.adjustable()) controls.add(new SettingComponent.FeatureValue(feature));
            if (feature.type() == FeatureModule.Type.WAYPOINT) {
                controls.add(new SettingComponent.Scale(element));
                controls.add(new SettingComponent.Position(element, true));
                controls.add(new SettingComponent.Position(element, false));
                controls.add(new SettingComponent.ResetLayout(element));
            }
            if (com.codex.pvphud.FeatureKeybinds.key(feature.type()) != null) controls.add(new SettingComponent.Keybind(feature));
        } else {
            controls.add(new SettingComponent.Scale(element));
            controls.add(new SettingComponent.Position(element, true));
            controls.add(new SettingComponent.Position(element, false));
            controls.add(new SettingComponent.ResetLayout(element));
        }
        this.settings = List.copyOf(controls);
    }
    public void layout(int x,int y,int width){this.x=x;this.y=y;this.width=width;expansion.animateTo(expanded?1:0);renderedHeight=totalHeight();}
    public void render(GuiGraphicsExtractor context, Minecraft client, Theme theme, int x, int y, int width, int mouseX, int mouseY) {
        layout(x,y,width);
        boolean hover = RenderUtil.hovered(mouseX, mouseY, x, y, width, 24);
        hoverMotion.animateTo(hover ? 1 : 0); toggleMotion.animateTo(element.enabled() ? 1 : 0);
        float hoverAmount=hoverMotion.value(), toggleAmount=toggleMotion.value();
        RoundedRenderer.fill(context,x,y,width,totalHeight(),9,com.codex.pvphud.render.ColorUtil.lerp(theme.panelHeader(),theme.accent(),hoverAmount*.15F));
        RoundedRenderer.fill(context,x+5,y+10,3,3,1,element.enabled()?theme.accent():theme.mutedText());
        context.text(client.font, Component.literal(client.font.plainSubstrByWidth(UiText.text(element.name()), Math.max(1, width - 62))), x + 13, y + 8,
                element.enabled() ? theme.text() : theme.mutedText(), false);
        RoundedRenderer.fill(context, x + width - 26, y + 7, 18, 10, 5, element.enabled() ? com.codex.pvphud.render.ColorUtil.withAlpha(theme.accent(), 145) : 0xFF3A414B);
        RoundedRenderer.fill(context, x + width - 25 + Math.round(toggleAmount*8), y + 8, 8, 8, 4,
                element.enabled() ? 0xFFF8FAFF : theme.mutedText());
        RoundedRenderer.fill(context,x+width-44,y+4,16,16,7,0x24000000);
        context.text(client.font, Component.literal(expanded ? "–" : "+"), x + width - 40, y + 7, theme.mutedText(), false);
        int visible = Math.round(settings.size() * 22 * expansion.value());
        renderedHeight = 24 + visible;
        if (visible > 0) {
            context.enableScissor(x, y + 24, x + width, y + 24 + visible);
            int sy = y + 26;
            for (SettingComponent setting : settings) {
                setting.bounds(x + 8, sy, width - 16).render(context, client, theme, mouseX, mouseY);
                sy += 22;
            }
            context.disableScissor();
        }
    }

    public boolean click(double mouseX, double mouseY, int button) {
        if (RenderUtil.hovered(mouseX, mouseY, x, y, width, 24)) {
            if (button == 0 && mouseX >= x + width - 44 && mouseX < x + width - 28) expanded = !expanded;
            else if (button == 0) element.setEnabled(!element.enabled());
            if (button == 1) expanded = !expanded;
            return true;
        }
        if (expanded && mouseY >= y + 26 && mouseY < y + renderedHeight) {
            for (SettingComponent setting : settings) if (setting.y + setting.height() <= y + renderedHeight && setting.click(mouseX, mouseY, button)) {
                if (setting.draggable()) dragging = setting;
                return true;
            }
        }
        return false;
    }

    public int totalHeight() {
        return 24 + Math.round(settings.size() * 22 * expansion.value());
    }

    public HudElement element() { return element; }
    public boolean drag(double mouseX) { if (dragging == null) return false; dragging.drag(mouseX); return true; }
    public void release() { dragging = null; }
}
