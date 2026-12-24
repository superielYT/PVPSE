package com.codex.pvphud;

import com.codex.pvphud.config.ConfigManager;
import com.codex.pvphud.hud.HudManager;
import com.codex.pvphud.theme.ThemeManager;
import java.util.function.BooleanSupplier;
import java.util.function.Consumer;
import java.util.function.IntConsumer;
import java.util.function.IntSupplier;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.components.EditBox;
import net.minecraft.client.gui.screens.ConfirmScreen;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;

final class ClientSettingsScreen extends Screen {
    private enum Tab { GENERAL, COMBAT, HITBOX, EFFECTS, AUDIO, STYLE, PROFILES, FPS, AIM, ITEMS, ENEMY, EXTRA }
    private final Screen parent;
    private final HudConfig config;
    private final ConfigManager profiles;
    private final HudManager hud;
    private Tab tab = Tab.GENERAL;
    private EditBox profileName;
    private String draftName = "";
    private String status = "";
    private boolean alertPage;
    private EditBox search;
    private String query = "";
    private int searchPage;
    private String focusLabel = "";
    private boolean restoreSearchFocus;

    ClientSettingsScreen(Screen parent, HudConfig config, ConfigManager profiles, HudManager hud) {
        super(com.codex.pvphud.gui.UiText.component("SETTINGS")); this.parent = parent; this.config = config; this.profiles = profiles; this.hud = hud;
    }

    private int x() { return (width - w()) / 2; }
    private int w() { return Math.min(420, width - 24); }
    private int top() { return Math.max(94, (height - 260) / 2 + 100); }

    protected void init() {
        profileName = null;
        boolean typing = restoreSearchFocus || (search != null && search.isFocused());
        restoreSearchFocus = false;
        search = addRenderableWidget(new EditBox(font, x(), top() - 76, w(), 20, com.codex.pvphud.gui.UiText.component("Search settings")));
        search.setHint(com.codex.pvphud.gui.UiText.component("Find settings: armor, geluid, HUD..."));
        search.setMaxLength(80); search.setValue(query);
        search.setResponder(value -> {
            if (query.equals(value)) return;
            rememberDraft(); query = value; searchPage = 0; status = ""; restoreSearchFocus = true; rebuildWidgets();
        });
        if (typing) setFocused(search);
        int gap = 4;
        for (Tab next : Tab.values()) {
            int row=next.ordinal()/6,column=next.ordinal()%6;
            int columns=Math.min(6,Tab.values().length-row*6),tw=(w()-gap*(columns-1))/columns;
            var button = addRenderableWidget(com.codex.pvphud.gui.PvpButton.styled(Component.literal(next == Tab.PROFILES ? "PROFILE" : next.name()), b -> {
                rememberDraft(); tab = next; query = ""; status = ""; rebuildWidgets();
            }).bounds(x() + column * (tw + gap), top() - 50 + row*24, tw, 20).build());
            button.active = next != tab || !query.isBlank();
        }
        int half = (w() - 6) / 2, y = top();
        if (!query.isBlank()) {
            var matches = SettingsSearch.find(query);
            int pages = Math.max(1, (matches.size() + 3) / 4);
            searchPage = Math.clamp(searchPage, 0, pages - 1);
            for (int i = searchPage * 4; i < Math.min(matches.size(), searchPage * 4 + 4); i++) {
                var result = matches.get(i);
                action(x(), y + (i % 4) * 22, w(), result.label() + "  > " + result.tab(), () -> {
                    query = ""; tab = Tab.valueOf(result.tab()); alertPage=java.util.Set.of("Low supplies","Potion expiry").contains(result.label()); focusLabel = result.label(); rebuildWidgets();
                });
            }
            if (pages > 1) {
                action(x(), y + 88, half, "Previous", () -> { searchPage = (searchPage + pages - 1) % pages; rebuildWidgets(); });
                action(x() + half + 6, y + 88, half, "Next", () -> { searchPage = (searchPage + 1) % pages; rebuildWidgets(); });
            }
            action(x(), height - 28, w(), "Done", this::onClose);
            return;
        }
        switch (tab) {
            case GENERAL -> {
                toggle(x(), y + 88, half, "Potion timers", () -> config.nativePotionTimers, v -> config.nativePotionTimers = v);
                toggle(x() + half + 6, y + 88, half, "Yellow saturation", () -> config.nativeSaturation, v -> config.nativeSaturation = v);
                toggle(x(), y, half, "HUD", () -> config.enabled, v -> config.enabled = v);
                toggle(x() + half + 6, y, half, "Notifications", () -> config.notifications, v -> config.notifications = v);
                toggle(x(), y + 22, half, "Hide on F3", () -> config.hideOnDebug, v -> config.hideOnDebug = v);
                toggle(x() + half + 6, y + 22, half, "No damage tilt", () -> config.suppressDamageTilt, v -> config.suppressDamageTilt = v);
                toggle(x(), y + 44, half, "Custom crosshair", () -> config.showCrosshair, v -> config.showCrosshair = v);
                toggle(x() + half + 6, y + 44, half, "Block Overlay", () -> config.blockOverlay, v -> config.blockOverlay = v);
                int presetWidth = (w() - 8) / 3;
                for (var preset : com.codex.pvphud.hud.PvpPreset.values()) {
                    String label = preset.name().substring(0, 1) + preset.name().substring(1).toLowerCase(java.util.Locale.ROOT) + " preset";
                    action(x() + preset.ordinal() * (presetWidth + 4), y + 66, presetWidth, label, () -> {
                        if (minecraft.player == null) { status = "Join a world first"; return; }
                        preset.apply(hud); config.enabled = true; minecraft.options.hideGui = false;
                        hud.arrange(minecraft); config.save(); profiles.save(hud);
                        status = label + " applied to this profile";
                    });
                }
            }
            case EXTRA -> {
                var preview=addRenderableWidget(com.codex.pvphud.gui.PvpButton.styled(com.codex.pvphud.gui.UiText.component("PREVIEW & FPS"),b->{alertPage=false;rebuildWidgets();}).bounds(x(),y,half,20).build());preview.active=alertPage;
                var alerts=addRenderableWidget(com.codex.pvphud.gui.PvpButton.styled(com.codex.pvphud.gui.UiText.component("WARNINGS"),b->{alertPage=true;rebuildWidgets();}).bounds(x()+half+6,y,half,20).build());alerts.active=!alertPage;
                if(!alertPage){
                    String[] detail={"High","Balanced","Light"};
                    action(x(),y+22,w(),"Trajectory detail: "+detail[config.trajectoryDetail]+" >",()->{config.trajectoryDetail=(config.trajectoryDetail+1)%3;config.save();rebuildWidgets();});
                    toggle(x(),y+44,w(),"Landing details",()->config.trajectoryDetails,v->config.trajectoryDetails=v);
                    toggle(x(),y+66,w(),"Adaptive effects",()->config.adaptiveEffects,v->{config.adaptiveEffects=v;PvpHudClient.getInstance().performance().refreshBudget();});
                    number(x(),y+88,w(),"FX particle limit",()->config.cosmeticParticleLimit,v->{config.cosmeticParticleLimit=v;PvpHudClient.getInstance().performance().refreshBudget();},0,48,8);
                }else{
                    toggle(x(),y+22,half,"Low supplies",()->config.lowStockAlerts,v->config.lowStockAlerts=v);
                    toggle(x()+half+6,y+22,half,"Supply sound",()->config.lowStockSound,v->config.lowStockSound=v);
                    int third=(w()-8)/3;
                    number(x(),y+44,third,"Pearls",()->config.pearlLowThreshold,v->config.pearlLowThreshold=v,0,16,1);
                    number(x()+third+4,y+44,third,"Totems",()->config.totemLowThreshold,v->config.totemLowThreshold=v,0,8,1);
                    number(x()+(third+4)*2,y+44,third,"Apples",()->config.appleLowThreshold,v->config.appleLowThreshold=v,0,16,1);
                    toggle(x(),y+66,half,"Potion expiry",()->config.potionExpiryAlerts,v->config.potionExpiryAlerts=v);
                    toggle(x()+half+6,y+66,half,"Potion sound",()->config.potionExpirySound,v->config.potionExpirySound=v);
                    number(x(),y+88,w(),"Expiry seconds",()->config.potionExpirySeconds,v->config.potionExpirySeconds=v,3,10,1);
                }
            }
            case ENEMY -> {
                toggle(x(),y,w(),"Enemy health",()->config.enemyHealth,v->config.enemyHealth=v);
                toggle(x(),y+22,w(),"Enemy totem pops",()->config.enemyTotemPops,v->config.enemyTotemPops=v);
                toggle(x(),y+44,w(),"Shield cooldown",()->config.showShieldCooldown,v->config.showShieldCooldown=v);
                toggle(x(),y+66,w(),"Pearl & gapple cooldowns",()->config.itemCooldowns,v->config.itemCooldowns=v);
            }
            case ITEMS -> {
                toggle(x(),y+88,half,"Fast XP",()->config.fastXp,v->{config.fastXp=v;if(v)config.xpUseInterval=1;rebuildWidgets();});
                number(x()+half+6,y+88,half,"XP interval ticks",()->config.xpUseInterval,v->config.xpUseInterval=v,1,4,1);
                toggle(x(), y, w(), "Container previews", () -> config.containerPreviews, v -> config.containerPreviews = v);
                toggle(x(), y + 22, w(), "Held food preview", () -> config.foodPreview, v -> config.foodPreview = v);
                toggle(x(), y + 66, half, "Clean hotbar", () -> config.cleanHotbar, v -> config.cleanHotbar = v);
                toggle(x()+half+6, y + 66, half, "BedWars resources", () -> config.bedwarsResources, v -> config.bedwarsResources = v);
                action(x(), y + 44, half, "MIDNIGHT EMBER", () -> {
                    ThemeManager.getInstance().setTheme("midnight"); profiles.save(hud); rebuildWidgets();
                });
                action(x()+half+6,y+44,half,"Ignite visuals: "+(BuiltinVisuals.enabled(minecraft)?"ON":"OFF"),()->{
                    BuiltinVisuals.setEnabled(minecraft,!BuiltinVisuals.enabled(minecraft));rebuildWidgets();
                });
            }
            case COMBAT -> {
                toggle(x(), y, w(), "Attack cooldown bar", () -> config.showAttackCooldown, v -> config.showAttackCooldown = v);
                toggle(x(), y + 22, half, "Low health alert", () -> config.showLowHealthWarning, v -> config.showLowHealthWarning = v);
                number(x() + half + 6, y + 22, half, "HP threshold", () -> config.lowHealthThreshold, v -> config.lowHealthThreshold = v, 2, 16, 2);
                toggle(x(), y + 44, half, "Armor alert", () -> config.showArmorWarning, v -> config.showArmorWarning = v);
                number(x() + half + 6, y + 44, half, "Durability %", () -> config.armorWarningPercent, v -> config.armorWarningPercent = v, 5, 50, 5);
                toggle(x(), y + 66, half, "Armor sound", () -> config.armorWarningSound, v -> config.armorWarningSound = v);
                number(x() + half + 6, y + 66, half, "Sound volume %", () -> config.armorSoundVolume, v -> config.armorSoundVolume = v, 0, 100, 10);
                toggle(x(), y + 88, half, "Toggle Sprint", () -> config.toggleSprintEnabled, v -> config.toggleSprintEnabled = v);
                toggle(x() + half + 6, y + 88, half, "Toggle Sneak", () -> config.toggleSneakEnabled, v -> config.toggleSneakEnabled = v);
            }
            case AIM -> {
                toggle(x(), y, w(), "Cooldown circle", () -> config.cooldownRing, v -> config.cooldownRing = v);
                toggle(x(), y + 22, w(), "Crosshair reactions", () -> config.crosshairReactions, v -> config.crosshairReactions = v);
                number(x(), y + 44, w(), "Circle radius", () -> config.cooldownRingRadius, v -> config.cooldownRingRadius = v, 10, 24, 2);
                toggle(x(), y + 66, w(), "Health indicator", () -> hud.find("health_indicator").map(e -> e.enabled()).orElse(false), v -> {
                    hud.find("health_indicator").ifPresent(e -> e.setEnabled(v));
                    if (v && minecraft.player != null && hud.find("health_indicator").map(e -> e.needsInitialPlacement()).orElse(false))
                        {
                        if (!hud.placeNewCards(minecraft, java.util.List.of("health_indicator"))) {
                            hud.find("health_indicator").ifPresent(e -> e.setEnabled(false));
                            status = "No free space: enable Health Indicator in the HUD picker.";
                            rebuildWidgets();
                        }
                    }
                    profiles.save(hud);
                });
                toggle(x(), y + 88, w(), "Projectile trajectory", () -> config.projectileTrajectory, v -> config.projectileTrajectory = v);
            }
            case HITBOX -> {
                number(x(), y + 88, w(), "Background opacity %", () -> config.hitboxBackgroundOpacity,
                        v -> config.hitboxBackgroundOpacity = v, 40, 100, 10);
                toggle(x(), y, half, "Melee hitboxes", () -> hud.feature(com.codex.pvphud.hud.FeatureModule.Type.MELEE_HITBOXES).map(e -> e.enabled()).orElse(false),
                        v -> hud.feature(com.codex.pvphud.hud.FeatureModule.Type.MELEE_HITBOXES).ifPresent(e -> e.setEnabled(v)));
                number(x() + half + 6, y, half, "View range", () -> hud.feature(com.codex.pvphud.hud.FeatureModule.Type.MELEE_HITBOXES).map(e -> (int)e.value()).orElse(12), v -> {
                    hud.feature(com.codex.pvphud.hud.FeatureModule.Type.MELEE_HITBOXES).ifPresent(e -> e.setValue(v)); profiles.save(hud);
                }, 2, 32, 1);
                toggle(x(), y + 22, half, "Swords", () -> config.hitboxSwords, v -> config.hitboxSwords = v);
                toggle(x() + half + 6, y + 22, half, "Mace", () -> config.hitboxMace, v -> config.hitboxMace = v);
                toggle(x(), y + 44, half, "Target only", () -> config.hitboxTargetOnly, v -> config.hitboxTargetOnly = v);
                toggle(x() + half + 6, y + 44, half, "Eye-level ring", () -> config.hitboxEyeLine, v -> config.hitboxEyeLine = v);
                number(x(), y + 66, half, "Line width", () -> config.hitboxLineWidth, v -> config.hitboxLineWidth = v, 1, 4, 1);
                toggle(x() + half + 6, y + 66, half, "State colors", () -> config.hitboxStateColors, v -> config.hitboxStateColors = v);
            }
            case EFFECTS -> {
                toggle(x(), y, half, "Hit marker", () -> config.showHitMarker, v -> config.showHitMarker = v);
                number(x() + half + 6, y, half, "Marker size", () -> config.hitMarkerSize, v -> config.hitMarkerSize = v, 3, 10, 1);
                toggle(x(), y + 22, half, "Damage flash", () -> config.showDamageFlash, v -> config.showDamageFlash = v);
                number(x() + half + 6, y + 22, half, "Flash %", () -> config.damageFlashOpacity, v -> config.damageFlashOpacity = v, 10, 100, 10);
                toggle(x(), y + 44, half, "Kill particles", () -> config.showKillParticles, v -> config.showKillParticles = v);
                number(x() + half + 6, y + 44, half, "Particles", () -> config.particleAmount, v -> config.particleAmount = v, 4, 48, 4);
                toggle(x(), y + 66, half, "Clean kill effect", () -> config.cleanKillEffect, v -> config.cleanKillEffect = v);
                toggle(x()+half+6, y + 66, half, "Potion timeline", () -> config.potionTimeline, v -> config.potionTimeline = v);
                toggle(x(), y + 88, half, "Hit color", () -> config.hitColor, v -> config.hitColor = v);
                number(x() + half + 6, y + 88, half, "Hit color %", () -> config.hitColorOpacity, v -> config.hitColorOpacity = v, 20, 100, 10);
            }
            case AUDIO -> {
                toggle(x(), y, w(), "PVPSE sound effects", () -> config.soundEffects, v -> config.soundEffects = v);
                number(x(), y + 22, w(), "PVPSE volume %", () -> config.soundVolume, v -> config.soundVolume = v, 0, 100, 10);
                toggle(x(), y + 44, half, "Menu sounds", () -> config.menuSounds, v -> config.menuSounds = v);
                toggle(x() + half + 6, y + 44, half, "Combat sounds", () -> config.combatSounds, v -> config.combatSounds = v);
                action(x(), y + 66, w(), "Sound pack: " + new String[]{"Ignite","Soft","Classic"}[Math.clamp(config.soundPack,0,2)] + " >", () -> {config.soundPack=(config.soundPack+1)%3;config.save();rebuildWidgets();PvpAudio.menu();});
                action(x(), y + 88, w(), "Preview sound", PvpAudio::menu);
            }
            case STYLE -> {
                toggle(x(),y+88,half,"Custom menus",()->config.customMenus,v->config.customMenus=v);
                toggle(x()+half+6,y+88,half,"Menu motion trails",()->config.menuTrails,v->config.menuTrails=v);
                var style = ThemeManager.getInstance().appearance();
                action(x(), y, w(), "Theme: " + ThemeManager.getInstance().getTheme().displayName() + " >", () -> {
                    ThemeManager.getInstance().cycle(); profiles.save(hud); rebuildWidgets();
                });
                number(x(), y + 22, half, "HUD opacity %", () -> style.opacity, v -> style.opacity = v, 20, 100, 10);
                toggle(x() + half + 6, y + 22, half, "Accent lines", () -> style.accents, v -> style.accents = v);
                toggle(x(), y + 44, half, "Panel shadows", () -> style.shadows, v -> style.shadows = v);
                toggle(x() + half + 6, y + 44, half, "Text shadow", () -> style.textShadow, v -> style.textShadow = v);
                action(x(), y + 66, half, "MINIMAL HUD", () -> {
                    style.opacity = 60; style.accents = false; style.shadows = false;
                    style.textShadow = true; profiles.save(hud); rebuildWidgets();
                });
                action(x() + half + 6, y + 66, half, "RESET STYLE", () -> {
                    ThemeManager.getInstance().setAppearance(null); profiles.save(hud); rebuildWidgets();
                });
            }
            case FPS -> {
                action(x(),y+88,half,"Performance comparison",()->minecraft.setScreen(new PerformanceCompareScreen(this)));
                toggle(x()+half+6,y+88,half,"Frametime graph",()->hud.find("frame_time").map(e->e.enabled()).orElse(false),v->{
                    hud.find("frame_time").ifPresent(e->e.setEnabled(v));
                    if(v && minecraft.player!=null && !hud.placeNewCards(minecraft,java.util.List.of("frame_time"))) {
                        hud.find("frame_time").ifPresent(e->e.setEnabled(false));status="No space: choose Frametime Graph in HUD editor > HUDs";
                    }
                    profiles.save(hud);
                });
                var performance = PvpHudClient.getInstance().performance();
                action(x(), y, w(), "FPS mode: " + config.performanceMode.label + " >", () -> {
                    performance.setMode(minecraft, config.performanceMode.next()); rebuildWidgets();
                });
                int third=(w()-8)/3;
                action(x(), y + 22, third, "Max FPS", () -> { performance.setMode(minecraft, PerformanceMode.MAX); rebuildWidgets(); });
                action(x()+third+4, y + 22, third, "Balanced", () -> { performance.setMode(minecraft, PerformanceMode.BALANCED); rebuildWidgets(); });
                action(x()+2*(third+4), y + 22, w()-2*(third+4), "Visual", () -> { performance.setMode(minecraft, PerformanceMode.VISUAL); rebuildWidgets(); });
                action(x(), y + 44, w(), "Restore previous settings", () -> { performance.setMode(minecraft, PerformanceMode.OFF); rebuildWidgets(); });
                toggle(x(), y + 66, half, "Light HUD", () -> config.performanceLightHud, v -> {
                    config.performanceLightHud = v; performance.refreshBudget();
                });
                toggle(x() + half + 6, y + 66, half, "Background 30 FPS", () -> config.backgroundFpsLimit, v -> config.backgroundFpsLimit = v);
            }
            case PROFILES -> {
                action(x(), y, w(), "Profile: " + profiles.activeProfile() + " >", () -> {
                    rememberDraft();
                    var names = profiles.profiles();
                    int next = (names.indexOf(profiles.activeProfile()) + 1) % names.size();
                    status = profiles.switchProfile(names.get(next), hud) ? "Profile loaded" : "Could not load profile";
                    rebuildWidgets();
                });
                profileName = addRenderableWidget(new EditBox(font, x(), y + 22, half, 20, com.codex.pvphud.gui.UiText.component("New profile name")));
                profileName.setHint(com.codex.pvphud.gui.UiText.component("New profile name..."));
                profileName.setMaxLength(32); profileName.setValue(draftName);
                action(x() + half + 6, y + 22, half, "COPY CURRENT", () -> {
                    rememberDraft();
                    boolean created = profiles.createProfile(draftName, hud);
                    status = created ? "Current HUD and theme copied" : "Use a new name (letters/numbers)";
                    if (created) draftName = "";
                    rebuildWidgets();
                });
                action(x(), y + 44, w(), "Reset HUD positions & scales", () -> {
                    rememberDraft();
                    minecraft.setScreen(new ConfirmScreen(yes -> {
                        if (yes) {
                            hud.elements().stream().filter(e -> !e.locked()).forEach(e -> e.resetLayout());
                            if (minecraft.player != null) hud.arrange(minecraft);
                            profiles.save(hud); status = "HUD layout restored";
                        }
                        minecraft.setScreen(this);
                    }, com.codex.pvphud.gui.UiText.component("Reset HUD layout?"), com.codex.pvphud.gui.UiText.component("Your module switches and other profiles are kept.")));
                });
                action(x(), y + 66, w(), "AUTO ARRANGE", () -> {
                    if (minecraft.player == null) { status = "Join a world first"; return; }
                    hud.arrange(minecraft); profiles.save(hud);
                    status = "HUD arranged; module switches kept";
                });
            }
        }
        action(x(), height - 28, w(), "Done", this::onClose);
        if (!focusLabel.isBlank()) {
            children().stream().filter(child -> child instanceof Button button && button.getMessage().getString().startsWith(focusLabel))
                    .findFirst().ifPresent(this::setFocused);
            focusLabel = "";
        }
    }

    private void action(int x, int y, int width, String label, Runnable action) {
        addRenderableWidget(com.codex.pvphud.gui.PvpButton.styled(Component.literal(label), b -> { PvpAudio.menu(); action.run(); }).bounds(x, y, width, 20).build());
    }
    private void toggle(int x, int y, int width, String label, BooleanSupplier get, Consumer<Boolean> set) {
        addRenderableWidget(com.codex.pvphud.gui.PvpButton.styled(Component.literal(label + ": " + (get.getAsBoolean() ? "ON" : "OFF")), b -> {
            set.accept(!get.getAsBoolean()); config.save();
            PvpAudio.toggle(get.getAsBoolean());
            b.setMessage(Component.literal(label + ": " + (get.getAsBoolean() ? "ON" : "OFF")));
        }).bounds(x, y, width, 20).build());
    }
    private void number(int x, int y, int width, String label, IntSupplier get, IntConsumer set, int min, int max, int step) {
        addRenderableWidget(com.codex.pvphud.gui.PvpButton.styled(Component.literal(label + ": " + get.getAsInt() + " >"), b -> {
            int next = get.getAsInt() + step; set.accept(next > max ? min : next); config.save();
            b.setMessage(Component.literal(label + ": " + get.getAsInt() + " >"));
        }).bounds(x, y, width, 20).build());
    }
    private void rememberDraft() { if (profileName != null) draftName = profileName.getValue(); }

    public void extractRenderState(GuiGraphicsExtractor c, int mx, int my, float delta) {
        var theme = ThemeManager.getInstance().getTheme();
        com.codex.pvphud.gui.MenuBackdrop.draw(c,width,height,theme);
        int bottom=Math.min(height-34,top()+134);
        com.codex.pvphud.render.RoundedRenderer.fill(c,x()-8,top()-54,w()+16,bottom-top()+54,11,theme.panel());
        c.text(font, com.codex.pvphud.gui.UiText.component("PVPSE / SETTINGS"), x(), top() - 90, theme.accent());
        String helper = switch (tab) {
            case EXTRA -> alertPage?"One supply notice per episode. Sounds default off.":"Adaptive effects reduce decoration; aim and HUD information stay available.";
            case AIM -> "Subtle attack readiness ring; hidden when fully charged.";
            case GENERAL -> "Gold: saturation. ~: last vanilla snapshot; synced servers are exact.";
            case ITEMS -> "Ignite visuals toggles bundled/standard Ignite packs. Other packs stay selected.";
            case ENEMY -> "Health uses hearts (2 HP = 1 heart). Server-visible values only.";
            case COMBAT -> "HP uses health points: 2 HP = 1 heart";
            case HITBOX -> "Sword/mace only. Other visible targets keep their outlines.";
            case EFFECTS -> "Click a value to increase it; maximum wraps to minimum";
            case AUDIO -> "Short rate-limited cues; Minecraft's master volume still applies.";
            case STYLE -> "HUD appearance is saved per profile. Clear Glass is optional.";
            case PROFILES -> "Profiles store HUD, utilities and theme. Alerts are global.";
            case FPS -> switch (config.performanceMode) {
                case OFF -> "OFF: previous settings. Presets reduce view distance and effects.";
                case BALANCED -> "Balanced: rounded HUD, soft glow, fewer particles.";
                case MAX -> "View <=6, sim <=5, fast leaves, simpler lighting and transparency.";
                case TURBO -> "View <=4, sim <=5, minimal weather and effects. Restore previous settings to disable.";
                case ADAPTIVE -> "Adjusts view distance slowly using real FPS. Cycle mode to OFF to restore.";
                case VISUAL -> "Visual: rich lighting, particles, clouds and full menu glow.";
            };
        };
        if (!query.isBlank() && SettingsSearch.find(query).isEmpty()) {
            c.text(font, com.codex.pvphud.gui.UiText.component("No settings found. Try armor, HUD or geluid."), x(), top() + 8, theme.mutedText());
        }
        int footer = top() + 116;
        if (query.isBlank() && footer < height - 39) {
            String message = status.isBlank() ? helper : status;
            c.text(font, Component.literal(font.plainSubstrByWidth(com.codex.pvphud.gui.UiText.text(message), w())), x(), footer, theme.mutedText());
        }
        super.extractRenderState(c, mx, my, delta);
    }
    public void removed() { rememberDraft(); config.save(); profiles.save(hud); super.removed(); }
    public void onClose() { if (minecraft != null) minecraft.setScreen(parent); }
    public boolean isPauseScreen() { return false; }
}
