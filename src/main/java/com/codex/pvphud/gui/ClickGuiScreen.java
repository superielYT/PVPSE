package com.codex.pvphud.gui;

import com.codex.pvphud.crosshair.CrosshairDrawerScreen;
import com.codex.pvphud.hud.HudEditor;
import com.codex.pvphud.hud.HudManager;
import com.codex.pvphud.hud.FeatureModule;
import com.codex.pvphud.theme.ThemeManager;
import com.codex.pvphud.theme.ThemeEditorScreen;
import com.codex.pvphud.waypoint.WaypointScreen;
import java.util.function.Function;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.input.MouseButtonEvent;
import net.minecraft.network.chat.Component;

public final class ClickGuiScreen extends Screen {
    private enum Filter { HOME, ALL, HUD, UTILITIES, ENABLED }
    private final HudManager hudManager;
    private final Panel hudPanel;
    private final Runnable save;
    private final Function<Screen, Screen> settings;
    private final Screen parent;
    private final java.util.function.BooleanSupplier hudEnabled;
    private final Runnable toggleHud;
    private final Runnable restoreHud;
    private SearchBar search;
    private String query = "";
    private Filter filter = Filter.HOME;
    private final MenuBackdrop.PointerGlow pointerGlow = new MenuBackdrop.PointerGlow();

    public ClickGuiScreen(HudManager hudManager, Runnable save, Function<Screen, Screen> settings,
                          Screen parent, java.util.function.BooleanSupplier hudEnabled, Runnable toggleHud, Runnable restoreHud) {
        super(Component.literal("PVPSE")); this.hudManager = hudManager; this.save = save; this.settings = settings;
        this.parent = parent; this.hudEnabled = hudEnabled; this.toggleHud = toggleHud; this.restoreHud = restoreHud;
        hudPanel = new Panel("MODULES", hudManager.elements());
    }
    private int sidebarWidth() { return Math.min(148, Math.max(100, width / 3)); }
    private int contentX() { return sidebarWidth() + 24; }
    private int contentWidth() { return width - contentX() - 12; }

    protected void init() {
        search = addRenderableWidget(new SearchBar(font, contentX(), 34, contentWidth()));
        search.setValue(query); search.setResponder(value -> query = value);
        int tabWidth = Math.max(12, (contentWidth() - 12) / 5);
        for (Filter next : Filter.values()) {
            var button = addRenderableWidget(com.codex.pvphud.gui.PvpButton.styled(Component.literal(switch (next) { case HOME -> "HOME"; case ALL -> "ALL"; case HUD -> "HUD"; case UTILITIES -> "TOOLS"; case ENABLED -> "ON"; }), b -> {
                filter = next; if (next == Filter.HOME) query = ""; applyFilter(); rebuildWidgets();
            }).bounds(contentX() + next.ordinal() * (tabWidth + 3), 59, tabWidth, 20).build());
            button.active = next != filter;
        }
        applyFilter();
        int step = sidebarStep();
        var editor = action(38, "HUD editor", () -> minecraft.setScreen(new HudEditor(hudManager, this, save)));
        editor.active = minecraft.player != null;
        action(38 + step, "Crosshair studio", () -> minecraft.setScreen(new CrosshairDrawerScreen(this)));
        action(38 + step * 2, "Waypoints", () -> minecraft.setScreen(new WaypointScreen(this)));
        action(38 + step * 3, "Settings & profiles", () -> minecraft.setScreen(settings.apply(this)));
        action(38 + step * 4, "Theme: " + ThemeManager.getInstance().getTheme().displayName(), () -> {
            ThemeManager.getInstance().cycle(); save.run(); rebuildWidgets();
        });
        action(38 + step * 5, "Custom theme", () -> minecraft.setScreen(new ThemeEditorScreen(this)));
        action(38 + step * 6, "HUD: " + (hudEnabled.getAsBoolean() ? "ON" : "OFF"), () -> {
            toggleHud.run(); rebuildWidgets();
        });
        action(38 + step * 7, "RESTORE HUD", () -> minecraft.setScreen(new net.minecraft.client.gui.screens.ConfirmScreen(yes -> {
            if (yes) restoreHud.run();
            minecraft.setScreen(this);
        }, Component.literal("Restore HUD visibility?"), Component.literal("Turns the HUD on and repositions cards. Hidden cards stay hidden; choose them in HUD editor > HUDs."))));
        action(height - 28, "Done", this::onClose);
    }
    private void applyFilter() {
        hudPanel.setCategory(element -> switch (filter) {
            case HOME, ALL -> true;
            case HUD -> !(element instanceof FeatureModule) || ((FeatureModule) element).type() == FeatureModule.Type.WAYPOINT;
            case UTILITIES -> element instanceof FeatureModule;
            case ENABLED -> element.enabled();
        });
    }
    private int sidebarStep() { return Math.min(24, Math.max(10, (height - 68) / 8)); }
    private Button action(int y, String label, Runnable action) {
        return addRenderableWidget(com.codex.pvphud.gui.PvpButton.styled(Component.literal(label), b -> action.run())
                .bounds(12, y, sidebarWidth(), Math.min(20, sidebarStep() - 1)).build());
    }
    public void extractRenderState(GuiGraphicsExtractor c, int mx, int my, float delta) {
        var theme = ThemeManager.getInstance().getTheme();
        MenuBackdrop.draw(c,width,height,theme);
        com.codex.pvphud.render.RoundedRenderer.fill(c,4,6,sidebarWidth()+16,height-12,12,theme.panel());
        c.fill(15,29,33,30,theme.accent());
        c.text(font, Component.literal("PVPSE"), 16, 15, theme.accent());
        c.text(font, Component.literal(font.plainSubstrByWidth("IGNITE / COMBAT CLIENT", contentWidth())), contentX(), 16, theme.mutedText());
        if (homeVisible()) drawHome(c, mx, my, theme);
        else hudPanel.render(c, minecraft, theme, contentX(), 85, contentWidth(), height - 116, mx, my, query);
        if (height > 225) {
            String hint = homeVisible() ? "Open a tab to customize your client" : minecraft.player == null ? "Join a world to see and edit the HUD" : "Click: toggle   |   Right-click / +: settings";
            c.text(font, Component.literal(font.plainSubstrByWidth(UiText.text(hint), contentWidth())), contentX(), height - 22, theme.mutedText());
        }
        if (height > 320) {
            long enabled = hudManager.elements().stream().filter(e -> e.enabled()).count();
            c.text(font, Component.literal(enabled + " modules enabled"), 16, height - 55, theme.mutedText());
        }
        super.extractRenderState(c, mx, my, delta);
    }
    private boolean homeVisible() { return filter == Filter.HOME && query.isBlank(); }

    private void drawHome(GuiGraphicsExtractor c, int mx, int my, com.codex.pvphud.theme.Theme theme) {
        int x = contentX(), y = 85, w = contentWidth(), h = Math.max(48, height - 116);
        if (w < 20) return;
        int hero = Math.min(68, h);
        com.codex.pvphud.render.RenderUtil.panel(c,x,y,w,hero,theme,theme.panel(),true,true);
        int artWidth=MenuBackdrop.adventureWidth(w,hero,com.codex.pvphud.render.RenderBudget.menuQuality());
        MenuBackdrop.adventure(c,x,y,w,hero,theme);
        pointerGlow.draw(c,x,y,w-artWidth,hero,mx,my,theme);
        homeText(c,"PVPSE / OVERDRIVE",x+10,y+11,w-20-artWidth,theme.accent());
        if (hero >= 44) homeText(c,"Performance cockpit",x+10,y+27,w-20-artWidth,theme.text());
        if (hero >= 60) homeText(c,minecraft.player == null ? "Client ready / join a world for HUD" : "In world / HUD controls ready",x+10,y+43,w-20-artWidth,theme.mutedText());
        int cardY = y + hero + 9, remaining = h - hero - 9;
        if (remaining < 24) return;
        int gap=6, cardW=(w-2*gap)/3;
        if(cardW<16)return;
        int cardH=Math.min(48,remaining);
        long enabled = hudManager.elements().stream().filter(e -> e.enabled()).count();
        homeCard(c, x, cardY, cardW, cardH, "FPS", Integer.toString(minecraft.getFps()), theme);
        homeCard(c, x+cardW+gap, cardY, cardW, cardH, "HUD", hudEnabled.getAsBoolean()?"ON":"OFF",theme);
        homeCard(c, x+2*(cardW+gap), cardY, w-2*(cardW+gap), cardH, "MODULES", Long.toString(enabled),theme);
        int nextY=cardY+cardH+8, tail=h-(nextY-y);
        if(tail>=28) {
            com.codex.pvphud.render.RenderUtil.panel(c,x,nextY,w,Math.min(40,tail),theme);
            var stats=com.codex.pvphud.FrameMonitor.stats();
            String low=stats.count()>0?Long.toString(Math.round(stats.lowOnePercent())):"--";
            homeText(c,com.codex.pvphud.render.RenderBudget.modeLabel()+" / 1% low: "+low,x+9,nextY+8,w-18,theme.text());
            if(tail>=38)homeText(c,"Adaptive FX "+com.codex.pvphud.render.RenderBudget.adaptiveLevel()+"  /  Theme: "+theme.displayName(),x+9,nextY+23,w-18,theme.mutedText());
        }
    }

    private void homeCard(GuiGraphicsExtractor c,int x,int y,int w,int h,String title,String value,com.codex.pvphud.theme.Theme theme) {
        com.codex.pvphud.render.RenderUtil.panel(c,x,y,w,h,theme);
        homeText(c,title,x+7,y+6,w-14,theme.mutedText());
        if(h>=29)homeText(c,value,x+7,y+20,w-14,theme.accent());
    }
    private void homeText(GuiGraphicsExtractor c,String text,int x,int y,int w,int color) {
        c.text(font,Component.literal(font.plainSubstrByWidth(UiText.text(text),Math.max(1,w))),x,y,color);
    }

    public boolean mouseClicked(MouseButtonEvent click, boolean doubled) {
        if (super.mouseClicked(click, doubled)) return true;
        return !homeVisible() && hudPanel.click(click.x(), click.y(), click.button(), query);
    }
    public boolean mouseScrolled(double x, double y, double horizontal, double vertical) { return (!homeVisible() && hudPanel.scroll(x, y, vertical, query)) || super.mouseScrolled(x, y, horizontal, vertical); }
    public boolean mouseDragged(MouseButtonEvent click, double dx, double dy) { return (!homeVisible() && hudPanel.drag(click.x(), click.y(), query)) || super.mouseDragged(click, dx, dy); }
    public boolean mouseReleased(MouseButtonEvent click) { hudPanel.release(); return super.mouseReleased(click); }
    @Override public boolean keyPressed(net.minecraft.client.input.KeyEvent input) {
        return com.codex.pvphud.FeatureKeybinds.capture(input, minecraft) || super.keyPressed(input);
    }
    public void removed() { com.codex.pvphud.FeatureKeybinds.cancel(); hudPanel.release(); save.run(); super.removed(); }
    public void onClose() { if (minecraft != null) minecraft.setScreen(parent); }
    public boolean isPauseScreen() { return false; }
}
