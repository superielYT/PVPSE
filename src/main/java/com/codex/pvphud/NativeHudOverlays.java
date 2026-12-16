package com.codex.pvphud;

import java.util.Comparator;
import java.util.Locale;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.entity.player.Player;

/** Small additions anchored to vanilla HUD elements, without extra HUD cards. */
public final class NativeHudOverlays {
    private static final String[] GOLD_OUTLINE = {
            "  ###    ", " #   #   ", "#     #  ", "#     #  ",
            " #   #   ", "  ### #  ", "     # # ", "      #  ", "         "
    };

    private NativeHudOverlays() {}

    public static void food(GuiGraphicsExtractor graphics, Player player, int y, int right) {
        Minecraft mc = Minecraft.getInstance();
        var mod = PvpHudClient.getInstance();
        if (mod == null || player != mc.player) return;
        float saturation = SaturationState.value(mc);
        boolean approximate=SaturationState.approximate(mc);
        var forecast = mod.foodPreviewEnabled() ? FoodForecast.held(player, saturation) : null;
        if (forecast != null && forecast.canEat() && (forecast.foodGain()>0 || forecast.saturationGain()>0)) {
            for (int half = player.getFoodData().getFoodLevel(); half < forecast.hunger(); half++)
                outlineHalf(graphics, right, y, half, 0xFF80E5FF, false);
            String text = !forecast.canEat() ? "Full - cannot eat yet" : "+" + forecast.foodGain() + " food  "
                    + (Float.isFinite(saturation) ? (approximate ? "~+" : "+") : "up to ")
                    + String.format(Locale.ROOT, "%.1f", forecast.saturationGain()) + " sat";
            graphics.pose().pushMatrix();
            try {
                float scale = Math.min(.9F, 88F / Math.max(1, mc.font.width(text)));
                graphics.pose().translate(right - 1F, y - 10F);
                graphics.pose().scale(scale, scale);
                graphics.text(mc.font, text, -mc.font.width(text), 0, 0xFFFFE699, true);
            } finally { graphics.pose().popMatrix(); }
        }
        if (mod.nativeSaturationEnabled()) saturation(graphics,right,y,saturation,forecast,approximate);
    }

    private static void saturation(GuiGraphicsExtractor c,int right,int y,float value,FoodForecast forecast,boolean approximate){
        if(!Float.isFinite(value))return;
        for(int icon=0;icon<10;icon++){
            int x=right-icon*8-9,filled=SaturationBar.pixels(value,icon);
            int predicted=forecast==null?filled:SaturationBar.pixels(forecast.saturation(),icon);
            if(filled==0 && predicted==0)continue;
            // One pixel inside the native icon footprint: no separate card or extra HUD row.
            c.fill(x+1,y+8,x+8,y+9,0x990F141D);
            if(filled>0)c.fill(x+8-filled,y+8,x+8,y+9,approximate?0xBBFFD34A:0xFFFFD34A);
            for(int pixel=filled;pixel<predicted;pixel++)if(pixel%2==0)
                c.fill(x+7-pixel,y+8,x+8-pixel,y+9,0xFFFFE699);
        }
        if(approximate && value>0)c.text(Minecraft.getInstance().font,"~",right+3,y,0xBBFFD34A,false);
    }

    private static void outlineHalf(GuiGraphicsExtractor c, int right, int y, int half, int color, boolean dashed) {
        int x = right - (half / 2) * 8 - 9;
        int from = half % 2 == 0 ? 0 : 4, to = half % 2 == 0 ? 4 : 9;
        for (int row = 0; row < GOLD_OUTLINE.length; row++) for (int col = from; col < to; col++)
            if (GOLD_OUTLINE[row].charAt(col) == '#' && (!dashed || (row + col) % 2 == 0))
                {
                    c.fill(x+col,y+row,x+col+1,y+row+1,color);
                }
    }

    public static void potions(GuiGraphicsExtractor graphics) {
        Minecraft mc = Minecraft.getInstance();
        var mod = PvpHudClient.getInstance();
        if (mod == null || (!mod.nativePotionTimersEnabled() && !mod.potionExpiryEnabled()) || mc.player == null
                || (mc.screen != null && mc.screen.showsActiveEffects())) return;
        int good = 0, bad = 0;
        // Match vanilla's ordering, separate rows, demo offset and icon visibility.
        for (var effect : mc.player.getActiveEffects().stream().sorted(Comparator.reverseOrder()).toList()) {
            if (!effect.showIcon()) continue;
            boolean beneficial = effect.getEffect().value().isBeneficial();
            int x = graphics.guiWidth() - 25 * (beneficial ? ++good : ++bad);
            int y = 1 + (mc.isDemo() ? 15 : 0) + (beneficial ? 0 : 26);
            boolean expiring=mod.potionExpiryEnabled()&&!effect.isInfiniteDuration()
                    &&effect.getDuration()>0&&effect.getDuration()<=mod.potionExpirySeconds()*20;
            if(expiring){
                int accent=effect.getDuration()<=40?0xFFFF7878:0xFFFFD45A;
                graphics.fill(x+2,y+23,x+23,y+25,accent);
            }
            if(!mod.nativePotionTimersEnabled())continue;
            String text = duration(effect);
            int color = effect.isInfiniteDuration() || effect.getDuration() > 200 ? 0xFFFFFFFF
                    : effect.getDuration() > 100 ? 0xFFFFD45A : 0xFFFF7878;
            graphics.pose().pushMatrix();
            try {
                graphics.pose().translate(x + 12F, y + 17F);
                float scale = Math.min(0.65F, 22F / Math.max(1, mc.font.width(text)));
                graphics.pose().scale(scale, scale);
                graphics.text(mc.font, text, -mc.font.width(text) / 2, 0, color, true);
            } finally {
                graphics.pose().popMatrix();
            }
        }
    }

    static String duration(MobEffectInstance effect) {
        if (effect.isInfiniteDuration()) return "\u221e";
        int seconds = Math.max(0, (int) Math.ceil(effect.getDuration() / 20.0));
        if (seconds >= 3600) return seconds / 3600 + "h" + String.format(Locale.ROOT, "%02d", seconds / 60 % 60);
        return seconds / 60 + ":" + String.format(Locale.ROOT, "%02d", seconds % 60);
    }
}
